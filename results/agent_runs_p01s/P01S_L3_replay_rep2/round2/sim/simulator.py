"""Discrete-event simulator of the two-server help desk (CLAUDE.md, System description)."""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8          # max customers in system (queue + service)
S2_THRESHOLD = 3      # Server 2 starts only if at least this many are waiting
_HERE = os.path.dirname(os.path.abspath(__file__))


def _load_default_params():
    with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as f:
        return json.load(f)


_DEFAULT_PARAMS = _load_default_params()


def _remaining_service(rng, e, mu, sigma):
    """Remaining service R = X - e, X lognormal conditioned on X > e (unconditional if e == 0)."""
    if e <= 0.0:
        return math.exp(mu + sigma * rng.standard_normal())
    fe = float(ndtr((math.log(e) - mu) / sigma))          # F(e)
    u = float(rng.uniform(fe, 1.0))                        # U on (F(e), 1)
    u = min(u, 1.0 - 1e-16)                                # guard against ndtri(1) = inf
    x = math.exp(mu + sigma * float(ndtri(u)))             # X = F^{-1}(U)
    return max(x - e, 0.0)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["mu"])
    sigma = float(p["sigma"])
    lam = float(p["lambda"][period])
    if fixed is None:
        fixed = {}
    fixed_arr = fixed.get("arrivals")
    fixed_svc = fixed.get("service")
    t_start = float(t_start)
    t_stop = float(t_stop)

    events = []

    # ---- initial state -------------------------------------------------------------
    st_ids = state.get("ids")
    queue_ids_in = list(st_ids["queue"]) if st_ids is not None else None
    server_ids_in = list(st_ids["servers"]) if st_ids is not None else None
    if queue_ids_in is None:
        queue_ids_in = [-(i + 1) for i in range(len(state["queue"]))]
    if server_ids_in is None:
        server_ids_in = [
            (-100 if state["servers"][0] is not None else None),
            (-101 if state["servers"][1] is not None else None),
        ]

    queue = deque()
    for i, a in enumerate(state["queue"]):
        queue.append({"id": queue_ids_in[i], "arr": float(a)})

    srv = [None, None]  # each: {'id', 'arr', 'start', 'total', 'end'} or None
    s2_busy = []        # (start, end) intervals of Server 2 service, for y2
    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        e = float(s["elapsed"])
        if s.get("total") is None:
            total = e + _remaining_service(rng, e, mu, sigma)
        else:
            total = float(s["total"])
        start = t_start - e
        end = max(start + total, t_start)
        srv[k] = {"id": server_ids_in[k], "arr": float(s["arr"]),
                  "start": start, "total": total, "end": end}
        if k == 1:
            s2_busy.append((start, end))

    # ---- arrivals ------------------------------------------------------------------
    if fixed_arr is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arr)]  # id = position in list
        arr_list.sort(key=lambda z: (z[0], z[1]))
        arr_list = [(a, i) for a, i in arr_list if t_start <= a < t_stop]
    else:
        arr_list = []
        if lam > 0.0:
            t = t_start
            n = 0
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= t_stop:
                    break
                arr_list.append((t, n))
                n += 1
    n_arr = len(arr_list)
    ai = 0

    # ---- service requirements -----------------------------------------------------
    svc_fixed = deque(float(x) for x in fixed_svc) if fixed_svc is not None else deque()

    def next_service():
        if svc_fixed:
            return svc_fixed.popleft()
        return math.exp(mu + sigma * rng.standard_normal())

    # ---- outputs -------------------------------------------------------------------
    departures = []   # (dep_time, arr_time)
    n_balk = 0

    def rec(time, kind, cust, server):
        if record:
            events.append((time, kind, cust, server))

    def start_service(k, cust, t):
        x = next_service()
        srv[k] = {"id": cust["id"], "arr": cust["arr"], "start": t,
                  "total": x, "end": t + x}
        rec(t, "start", cust["id"], k + 1)
        if k == 1:
            s2_busy.append((t, t + x))

    def apply_server1_rule(t):
        if srv[0] is None and queue:
            start_service(0, queue.popleft(), t)

    def check_server2(t):
        if srv[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(1, queue.popleft(), t)   # front of the queue (waited longest)

    # ---- main event loop -----------------------------------------------------------
    while True:
        t_arr = arr_list[ai][0] if ai < n_arr else math.inf
        ends = [s["end"] for s in srv if s is not None]
        t_dep = min(ends) if ends else math.inf
        t = min(t_arr, t_dep)
        if t == math.inf or t >= t_stop:
            break

        # Step 1: service completions at t (Server 1 first).
        for k in (0, 1):
            s = srv[k]
            if s is None or s["end"] != t:
                continue
            srv[k] = None
            rec(t, "depart", s["id"], k + 1)
            departures.append((t, s["arr"]))
            if k == 0:
                apply_server1_rule(t)
            else:
                check_server2(t)            # check (a)

        # Step 2: arrivals at t, in arrival order.
        while ai < n_arr and arr_list[ai][0] == t:
            a, cid = arr_list[ai]
            ai += 1
            in_system = len(queue) + sum(1 for s in srv if s is not None)
            if in_system >= CAPACITY:
                rec(t, "balk", cid, None)
                n_balk += 1
            else:
                queue.append({"id": cid, "arr": a})
                rec(t, "arrive", cid, None)
                apply_server1_rule(t)
                check_server2(t)            # check (b)

    # ---- outputs over [t_start, t_stop) --------------------------------------------
    dep_in = [d - a for d, a in departures if t_start <= d < t_stop]
    y1 = float(np.mean(dep_in)) if dep_in else float("nan")

    window = t_stop - t_start
    if window > 0:
        busy2 = 0.0
        for s_, e_ in s2_busy:
            lo = max(s_, t_start)
            hi = min(e_, t_stop)
            if hi > lo:
                busy2 += hi - lo
        y2 = busy2 / window
    else:
        y2 = float("nan")

    out = {"y": (y1, y2), "n_balk": int(n_balk)}
    if record:
        state_out = {
            "queue": [c["arr"] for c in queue],
            "servers": [
                (None if s is None else
                 {"arr": s["arr"], "elapsed": t_stop - s["start"], "total": s["total"]})
                for s in srv
            ],
            "ids": {
                "queue": [c["id"] for c in queue],
                "servers": [(None if s is None else s["id"]) for s in srv],
            },
        }
        out["events"] = events
        out["state"] = state_out
    return out
