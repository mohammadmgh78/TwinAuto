"""Discrete-event simulation of the help desk (two servers, one FCFS queue, capacity 8).

Logic follows the System description in CLAUDE.md exactly. Input models:
- arrivals: Poisson process with one rate per half-hour period (fitted in fit.py)
- service requirements: lognormal(mu, sigma), same for both servers
- remaining service of a customer in service at t_start with unknown total:
  conditional lognormal draw given the elapsed service (inverse-CDF method)
"""

import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
OVERFLOW_THRESHOLD = 5          # Server 2 starts only if at least this many are waiting
PERIOD_LENGTH = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
with open(_PARAMS_PATH, "r", encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

_DEFAULT_SERVER_IDS = (-100, -101)


def _draw_service(rng, mu, sigma):
    """Service requirement exp(mu + sigma Z)."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_total_given_elapsed(e, mu, sigma, rng):
    """Total service T drawn from the lognormal conditioned on exceeding e.

    T = F^-1(F(e) + U (1 - F(e))). If F(e) is numerically 1, the remaining
    time is zero, so T = e.
    """
    if e > 0.0:
        fe = float(ndtr((math.log(e) - mu) / sigma))
    else:
        fe = 0.0
    if fe >= 1.0 - 1e-12:
        return e
    u = rng.random()
    while u <= 0.0:
        u = rng.random()
    p = fe + u * (1.0 - fe)
    if p >= 1.0:
        return e
    return math.exp(mu + sigma * float(ndtri(p)))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognormal_mu"])
    sigma = float(params["service_lognormal_sigma"])
    rates = params["arrival_rate_per_min"]

    t_start = float(t_start)
    t_stop = float(t_stop)
    if not t_stop > t_start:
        raise ValueError("t_stop must be greater than t_start")

    fixed = fixed or {}
    fixed_arrivals = fixed.get("arrivals")
    fixed_service = fixed.get("service")

    # ---- initial state -------------------------------------------------------
    queue = deque()
    queue_arr = [float(a) for a in state.get("queue", [])]
    ids = state.get("ids") or {}
    queue_ids = ids.get("queue")
    if queue_ids is None:
        queue_ids = [-(i + 1) for i in range(len(queue_arr))]
    else:
        queue_ids = [int(c) for c in queue_ids]
    if len(queue_ids) != len(queue_arr):
        raise ValueError("ids['queue'] does not match the queue length")
    for a, c in zip(queue_arr, queue_ids):
        queue.append((a, c))

    server_ids_in = ids.get("servers")
    servers = [None, None]           # index 0 = Server 1, index 1 = Server 2
    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        if server_ids_in is not None and server_ids_in[k] is not None:
            cid = int(server_ids_in[k])
        else:
            cid = _DEFAULT_SERVER_IDS[k]
        e = max(float(s["elapsed"]), 0.0)
        arr = float(s["arr"])
        given_total = s.get("total")
        if given_total is not None:
            total = float(given_total)
        else:
            total = _draw_total_given_elapsed(e, mu, sigma, rng)
        # Departure at t_start + (T - e); a non-positive remainder departs at t_start.
        dep = t_start + max(total - e, 0.0)
        # The service began at t_start - e (elapsed service e before t_start).
        begin = t_start - e
        servers[k] = {"arr": arr, "id": cid, "begin": begin, "total": total, "dep": dep}

    # ---- arrivals -----------------------------------------------------------
    if fixed_arrivals is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arrivals)
                    if t_start <= float(a) < t_stop]
        arr_list.sort(key=lambda x: (x[0], x[1]))
    else:
        lam = float(rates[int(period)])
        arr_list = []
        if lam > 0.0:
            t = t_start
            i = 0
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= t_stop:
                    break
                arr_list.append((t, i))
                i += 1
    n_arr = len(arr_list)
    arr_i = 0

    # ---- service requirements from the fixed list ---------------------------
    service_list = None if fixed_service is None else [float(v) for v in fixed_service]
    service_ptr = 0

    def next_service():
        nonlocal service_ptr
        if service_list is not None and service_ptr < len(service_list):
            v = service_list[service_ptr]
            service_ptr += 1
            return v
        return _draw_service(rng, mu, sigma)

    # ---- outputs and recording ----------------------------------------------
    events = [] if record else None
    n_balk = 0
    y1_sum = 0.0
    y1_n = 0
    busy2 = 0.0
    seg2_start = t_start if servers[1] is not None else None

    def start_service(k, t):
        """Start the front customer on server index k at time t."""
        nonlocal seg2_start
        arr, cid = queue.popleft()
        total = next_service()
        servers[k] = {"arr": arr, "id": cid, "begin": t, "total": total, "dep": t + total}
        if events is not None:
            events.append((t, "start", cid, k + 1))
        if k == 1:
            seg2_start = t

    # ---- event loop ----------------------------------------------------------
    inf = math.inf
    while True:
        dep1 = servers[0]["dep"] if servers[0] is not None else inf
        dep2 = servers[1]["dep"] if servers[1] is not None else inf
        t_arr = arr_list[arr_i][0] if arr_i < n_arr else inf
        t = min(dep1, dep2, t_arr)
        if t == inf or t >= t_stop:
            break

        triggered = False

        # Step 1: departures at t (Server 1 first, then Server 2).
        for k in (0, 1):
            srv = servers[k]
            if srv is not None and srv["dep"] == t:
                y1_sum += t - srv["arr"]
                y1_n += 1
                if events is not None:
                    events.append((t, "depart", srv["id"], k + 1))
                if k == 1:
                    busy2 += t - seg2_start
                    seg2_start = None
                servers[k] = None
                triggered = True

        # Step 2: arrivals at t, in customer-id order.
        while arr_i < n_arr and arr_list[arr_i][0] == t:
            _, cid = arr_list[arr_i]
            arr_i += 1
            in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if in_system >= CAPACITY:
                n_balk += 1
                if events is not None:
                    events.append((t, "balk", cid, None))
            else:
                if events is not None:
                    events.append((t, "arrive", cid, None))
                queue.append((t, cid))
                triggered = True

        # Step 3: start checks, Server 1 first, then Server 2.
        if triggered:
            if servers[0] is None and len(queue) > 0:
                start_service(0, t)
            if servers[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
                start_service(1, t)

    # Server 2 still serving at t_stop: count busy time up to t_stop.
    if seg2_start is not None:
        busy2 += t_stop - seg2_start

    y1 = y1_sum / y1_n if y1_n > 0 else float("nan")
    y2 = busy2 / (t_stop - t_start)
    result = {"y": (y1, y2), "n_balk": n_balk}

    if record:
        def server_out(srv):
            if srv is None:
                return None
            return {"arr": srv["arr"], "elapsed": t_stop - srv["begin"], "total": srv["total"]}

        result["events"] = events
        result["state"] = {
            "queue": [a for a, _ in queue],
            "servers": [server_out(servers[0]), server_out(servers[1])],
            "ids": {
                "queue": [c for _, c in queue],
                "servers": [servers[0]["id"] if servers[0] is not None else None,
                            servers[1]["id"] if servers[1] is not None else None],
            },
        }
    return result
