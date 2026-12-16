"""Discrete-event simulator of the help desk (two servers, one queue, 30-minute periods).

Implements the System description in CLAUDE.md exactly:
  - capacity 8 (N = queue + customers in service); arrivals balk when N = 8
  - Server 1 takes the head of the queue; checked when idle after its own departure
    and at arrival step 2a
  - Server 2 is an overflow server: starts the HEAD customer only if >= 3 are waiting;
    checked when it becomes idle after its own departure and at arrival step 2b
  - non-preemptive service; lognormal service requirements
  - events at the same instant: departures (Server 1 before Server 2), then arrivals in order
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import log_ndtr, ndtri_exp

CAPACITY = 8
OVERFLOW_THRESHOLD = 3   # Server 2 starts only if at least this many are waiting
PERIOD_LENGTH = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _fh:
    _DEFAULT_PARAMS = json.load(_fh)


def _draw_fresh_service(mu, sigma, rng):
    """S = exp(Normal(mu, sigma)): a fresh lognormal service requirement."""
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_remaining_total(e, mu, sigma, rng):
    """Total requirement S of a customer already served for e minutes.

    S = F^{-1}(F(e) + U(1 - F(e))), i.e. lognormal conditioned on S > e.
    For e <= 0 this is an ordinary lognormal draw.
    Computed with survival functions for numerical stability:
      log SF(S) = log SF(e) + log(1 - U), z = -ndtri_exp(log SF target), S = exp(mu + sigma z).
    """
    if e <= 0.0:
        return _draw_fresh_service(mu, sigma, rng)
    z_e = (math.log(e) - mu) / sigma
    log_sf_e = float(log_ndtr(-z_e))            # log(1 - F(e))
    u = float(rng.random())
    log_sf_s = log_sf_e + math.log1p(-u)        # log(1 - F(S)) = log(1-F(e)) + log(1-U)
    z = -float(ndtri_exp(log_sf_s))
    return float(math.exp(mu + sigma * z))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    See CLAUDE.md, Interface, for the argument formats.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["mu"])
    sigma = float(params["sigma"])
    lam = float(params["lambda"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    L = t_stop - t_start

    # ---------- initial state ----------
    ids_in = state.get("ids") or {}
    q_ids_in = ids_in.get("queue")
    s_ids_in = ids_in.get("servers")
    queue_states = list(state.get("queue") or [])
    if q_ids_in is None:
        q_ids_in = [-(i + 1) for i in range(len(queue_states))]
    if s_ids_in is None:
        s_ids_in = [-100, -101]

    queue = deque()
    for a, cid in zip(queue_states, q_ids_in):
        queue.append({"id": int(cid), "arr": float(a)})

    servers = [None, None]
    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _draw_remaining_total(e, mu, sigma, rng)
        total = float(total)
        remaining = max(total - e, 0.0)
        servers[k] = {
            "id": int(s_ids_in[k]),
            "arr": float(s["arr"]),
            "start": t_start - e,           # service began at t_start - elapsed
            "total": total,
            "dep": t_start + remaining,
        }

    # ---------- arrivals ----------
    fixed_arrivals = fixed.get("arrivals") if fixed else None
    fixed_service = fixed.get("service") if fixed else None
    svc_idx = 0

    if fixed_arrivals is not None:
        pending = [(float(t), i) for i, t in enumerate(fixed_arrivals)
                   if t_start <= float(t) < t_stop]
        pending.sort(key=lambda x: (x[0], x[1]))
        arr_iter = iter(pending)
        next_arr = next(arr_iter, None)

        def peek_arrival():
            return None if next_arr is None else (next_arr[0], next_arr[1])

        def pop_arrival():
            nonlocal next_arr
            cur = next_arr
            next_arr = next(arr_iter, None)
            return cur
    else:
        sim_count = {"n": 0, "t": t_start}
        sim_next = {"t": None}

        def _gen_next():
            if lam <= 0.0:
                sim_next["t"] = math.inf
                return
            t = sim_count["t"] + float(rng.exponential(1.0 / lam))
            sim_count["t"] = t
            sim_next["t"] = t

        _gen_next()

        def peek_arrival():
            t = sim_next["t"]
            if t is None or t >= t_stop:
                return None
            return (t, sim_count["n"])

        def pop_arrival():
            t = sim_next["t"]
            cid = sim_count["n"]
            sim_count["n"] += 1
            _gen_next()
            return (t, cid)

    # ---------- service requirements ----------
    def draw_service():
        nonlocal svc_idx
        if fixed_service is not None and svc_idx < len(fixed_service):
            v = float(fixed_service[svc_idx])
            svc_idx += 1
            return v
        return _draw_fresh_service(mu, sigma, rng)

    # ---------- bookkeeping ----------
    events = []
    departures_tt = []      # (dep_time - arr_time) for customers departing in the window
    n_balk = 0
    s2_intervals = []       # [start, scheduled end] of every Server 2 service
    for k in (0, 1):
        if servers[k] is not None and k == 1:
            s2_intervals.append([servers[k]["start"], servers[k]["dep"]])

    def start_service(k, cust, t):
        total = draw_service()
        servers[k] = {"id": cust["id"], "arr": cust["arr"], "start": t,
                      "total": total, "dep": t + total}
        events.append((t, "start", cust["id"], k + 1))
        if k == 1:
            s2_intervals.append([t, t + total])

    def server1_check(t):
        if servers[0] is None and queue:
            start_service(0, queue.popleft(), t)

    def server2_check(t):
        if servers[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
            start_service(1, queue.popleft(), t)   # head of the queue (longest waiting)

    def in_system():
        return len(queue) + (servers[0] is not None) + (servers[1] is not None)

    # ---------- main event loop ----------
    while True:
        # candidate events: (time, class, seq); class 0 = departure, 1 = arrival
        best = None
        for k in (0, 1):
            if servers[k] is not None:
                cand = (servers[k]["dep"], 0, k)      # Server 1 before Server 2 at ties
                if best is None or cand < best:
                    best = cand
        arr = peek_arrival()
        if arr is not None:
            cand = (arr[0], 1, arr[1])
            if best is None or cand < best:
                best = cand
        if best is None:
            break
        t = best[0]
        if t >= t_stop:
            break

        if best[1] == 0:
            # departure from Server k
            k = best[2]
            cust = servers[k]
            servers[k] = None
            departures_tt.append(t - cust["arr"])
            events.append((t, "depart", cust["id"], k + 1))
            if k == 0:
                server1_check(t)
            else:
                server2_check(t)
        else:
            # arrival (in order of arrival)
            a_time, cid = pop_arrival()
            t = a_time
            if in_system() == CAPACITY:
                n_balk += 1
                events.append((t, "balk", cid, None))
                continue
            events.append((t, "arrive", cid, None))
            new = {"id": cid, "arr": t}
            if servers[0] is None:
                # step 2a: Server 1 idle
                if not queue:
                    start_service(0, new, t)
                else:
                    queue.append(new)
                    server1_check(t)
            else:
                # step 2b: Server 1 busy -> join tail; Server 2 check if idle
                queue.append(new)
                if servers[1] is None:
                    server2_check(t)

    # ---------- outputs over [t_start, t_stop) ----------
    y1 = float(np.mean(departures_tt)) if departures_tt else float("nan")
    busy2 = 0.0
    for s0, s1 in s2_intervals:
        lo = max(s0, t_start)
        hi = min(s1, t_stop)
        if hi > lo:
            busy2 += hi - lo
    y2 = busy2 / L if L > 0 else float("nan")

    result = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_queue = [c["arr"] for c in queue]
        end_queue_ids = [c["id"] for c in queue]
        end_servers = []
        end_server_ids = []
        for k in (0, 1):
            s = servers[k]
            if s is None:
                end_servers.append(None)
                end_server_ids.append(None)
            else:
                end_servers.append({
                    "arr": s["arr"],
                    "elapsed": t_stop - s["start"],
                    "total": s["total"],
                })
                end_server_ids.append(s["id"])
        result["events"] = events
        result["state"] = {
            "queue": end_queue,
            "servers": end_servers,
            "ids": {"queue": end_queue_ids, "servers": end_server_ids},
        }
    return result
