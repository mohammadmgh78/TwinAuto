"""Discrete-event simulation of the help desk (see CLAUDE.md, System description).

Logic implemented exactly as stated:
  - two servers, one FCFS queue, at most 8 customers in the system (queue + service);
  - balking: an arrival finding 8 in the system leaves at once (balk event);
  - Server 1 starts the head of the queue whenever it is idle and the queue is non-empty
    (checked when it frees up and when a customer joins the queue);
  - Server 2 starts the head of the queue whenever it is idle and at least 3 are waiting
    (checked when it frees up and when a customer joins the queue); at most one start per check;
  - non-preemptive service; service requirement fixed when service starts;
  - order at one instant: all departures (Server 1 before Server 2, start rule of the freed
    server after each), then all arrivals in order (balking rule; then Server 1 rule, then
    Server 2 rule if the customer joined the queue).

Input models:
  - arrivals: Poisson, one rate per half-hour period (params['arrival_rate_per_min']);
  - service requirements: lognormal exp(X), X ~ N(mu, sigma) (params['mu'], params['sigma']);
  - customer in service at t_start with unknown total: full requirement drawn from the
    lognormal conditional on exceeding the elapsed service e (inverse-CDF on [F(e), 1)).
"""

import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8            # maximum number in the system (queue + service)
OVERFLOW_THRESHOLD = 3  # Server 2 starts only when at least this many are waiting (front one included)

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

_INF = math.inf


class _Cust:
    __slots__ = ("arr", "id", "start", "end", "total")

    def __init__(self, arr, cid):
        self.arr = arr
        self.id = cid
        self.start = None
        self.end = None
        self.total = None


def _draw_conditional_total(e, mu, sigma, rng):
    """Full requirement drawn from the lognormal conditional on exceeding e.

    F is the lognormal CDF: F(e) = Phi((ln e - mu)/sigma). Draw U uniform on [F(e), 1)
    and return F^-1(U) = exp(mu + sigma * Phi^-1(U)).
    """
    if e > 0.0:
        f_e = float(ndtr((math.log(e) - mu) / sigma))
    else:
        f_e = 0.0
    lo = f_e
    hi = 1.0
    u = lo + (hi - lo) * float(rng.random())
    # Guard the endpoints so that the inverse CDF stays finite and positive.
    u = min(max(u, np.nextafter(0.0, 1.0)), np.nextafter(1.0, 0.0))
    return float(math.exp(mu + sigma * float(ndtri(u))))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["mu"])
    sigma = float(p["sigma"])
    rates = p["arrival_rate_per_min"]

    t0 = float(t_start)
    t1 = float(t_stop)

    fixed = fixed or {}
    fixed_arrivals = fixed.get("arrivals")
    fixed_service = fixed.get("service")

    # ---- initial state -------------------------------------------------------------
    ids_in = state.get("ids") or {}
    q_times = [float(a) for a in state.get("queue", [])]
    q_ids = ids_in.get("queue")
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(q_times))]
    s_ids = ids_in.get("servers")
    if s_ids is None:
        s_ids = [-100, -101]

    queue = deque()
    for a, cid in zip(q_times, q_ids):
        queue.append(_Cust(a, int(cid)))

    servers = [None, None]
    s2_intervals = []  # (start, end) of each service run by Server 2, for y2
    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        c = _Cust(float(s["arr"]), int(s_ids[k]))
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _draw_conditional_total(e, mu, sigma, rng)
        else:
            total = float(total)
        c.start = t0 - e
        c.total = total
        c.end = max(c.start + total, t0)  # a customer with total - elapsed = 0 leaves at t0
        servers[k] = c
        if k == 1:
            s2_intervals.append((c.start, c.end))

    # ---- arrivals ------------------------------------------------------------------
    # arr_list: (time, customer id), sorted by time; ids are positions in the whole-period list.
    if fixed_arrivals is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arrivals)]
        arr_list.sort(key=lambda x: x[0])  # stable: equal times keep list order
        arr_list = [x for x in arr_list if t0 <= x[0] < t1]
    else:
        lam = float(rates[period])
        arr_list = []
        if lam > 0.0:
            t = t0
            n = 0
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t1:
                    break
                arr_list.append((t, n))
                n += 1
    ai = 0

    # ---- service requirements ------------------------------------------------------
    svc_idx = 0

    def next_service():
        nonlocal svc_idx
        if fixed_service is not None and svc_idx < len(fixed_service):
            v = float(fixed_service[svc_idx])
            svc_idx += 1
            return v
        return float(math.exp(rng.normal(mu, sigma)))

    # ---- outputs -------------------------------------------------------------------
    events = [] if record else None
    sojourns = []
    n_balk = 0

    def start_service(k, t):
        c = queue.popleft()
        total = next_service()
        c.start = t
        c.total = total
        c.end = t + total
        servers[k] = c
        if k == 1:
            s2_intervals.append((c.start, c.end))
        if record:
            events.append((t, "start", c.id, k + 1))

    def start_rule_server1(t):
        if servers[0] is None and len(queue) >= 1:
            start_service(0, t)

    def start_rule_server2(t):
        if servers[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
            start_service(1, t)

    # ---- event loop ----------------------------------------------------------------
    while True:
        t_arr = arr_list[ai][0] if ai < len(arr_list) else _INF
        t_dep = _INF
        for c in servers:
            if c is not None and c.end < t_dep:
                t_dep = c.end
        t = t_arr if t_arr < t_dep else t_dep
        if t >= t1 or t == _INF:
            break

        if t_dep <= t_arr:
            # Departures at instant t: Server 1 before Server 2.
            if servers[0] is not None and servers[0].end == t:
                c = servers[0]
                servers[0] = None
                if record:
                    events.append((t, "depart", c.id, 1))
                sojourns.append(t - c.arr)
                start_rule_server1(t)
            else:
                c = servers[1]
                servers[1] = None
                if record:
                    events.append((t, "depart", c.id, 2))
                sojourns.append(t - c.arr)
                start_rule_server2(t)
        else:
            # Arrival at instant t (arrivals are processed in arrival order).
            _, cid = arr_list[ai]
            ai += 1
            in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if in_system >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            else:
                queue.append(_Cust(t, cid))
                if record:
                    events.append((t, "arrive", cid, None))
                start_rule_server1(t)
                start_rule_server2(t)

    # ---- window outputs ------------------------------------------------------------
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    window = t1 - t0
    if window > 0.0:
        busy2 = 0.0
        for s_, e_ in s2_intervals:
            lo = max(s_, t0)
            hi = min(e_, t1)
            if hi > lo:
                busy2 += hi - lo
        y2 = busy2 / window
    else:
        y2 = float("nan")

    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        srv_out = []
        srv_ids = []
        for k in (0, 1):
            c = servers[k]
            if c is None:
                srv_out.append(None)
                srv_ids.append(None)
            else:
                srv_out.append({"arr": c.arr, "elapsed": t1 - c.start, "total": c.total})
                srv_ids.append(c.id)
        out["events"] = events
        out["state"] = {
            "queue": [c.arr for c in queue],
            "servers": srv_out,
            "ids": {"queue": [c.id for c in queue], "servers": srv_ids},
        }
    return out
