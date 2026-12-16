"""Discrete-event simulation of the two-server help desk (see System description).

Public entry point: simulate_period(...).
Parameters are loaded once at import from sim/params.json (written by fit.py).
"""

import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

CAPACITY = 8          # max customers in the system
S2_THRESHOLD = 3      # Server 2 starts only if at least this many are waiting


def _conditional_total(e, mu, sigma, rng):
    """Full requirement S drawn from the lognormal conditioned on S > e."""
    if e > 0:
        u = float(norm.cdf((math.log(e) - mu) / sigma))
    else:
        u = 0.0
    U = float(rng.uniform(0.0, 1.0))
    p = u + U * (1.0 - u)
    return math.exp(mu + sigma * float(norm.ppf(p)))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["mu"])
    sigma = float(params["sigma"])
    lam = float(params["arrival_rate"][int(period)])

    t0 = float(t_start)
    t1 = float(t_stop)
    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_svc = fixed.get("service")

    # ---- initial state -------------------------------------------------
    ids_in = state.get("ids") or {}
    q_ids = ids_in.get("queue")
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(state["queue"]))]
    sv_ids = ids_in.get("servers")
    if sv_ids is None:
        sv_ids = [-100, -101]

    queue = deque()
    for a, cid in zip(state["queue"], q_ids):
        queue.append((float(a), int(cid)))

    servers = [None, None]  # each: dict(arr, id, start, end, total)
    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        arr = float(s["arr"])
        e = float(s["elapsed"])
        tot = s.get("total")
        if tot is None:
            tot = _conditional_total(e, mu, sigma, rng)   # Server 1 before Server 2
        tot = float(tot)
        cid = sv_ids[k]
        cid = int(cid) if cid is not None else (-100 if k == 0 else -101)
        end = max(t0 + (tot - e), t0)
        servers[k] = {"arr": arr, "id": cid, "start": t0 - e, "end": end, "total": tot}

    # ---- arrivals ------------------------------------------------------
    arr_list = []
    if fixed_arr is not None:
        for i, t in enumerate(fixed_arr):
            t = float(t)
            if t >= t0:                 # arrivals before t_start are already in state
                arr_list.append((t, i))
    else:
        n = 0
        if lam > 0:
            t = t0
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t1:
                    break
                arr_list.append((t, n))
                n += 1
    arr_list.sort(key=lambda x: (x[0], x[1]))
    ai = 0

    # ---- bookkeeping ---------------------------------------------------
    events = [] if record else None
    n_balk = 0
    y1_sum = 0.0
    y1_n = 0
    busy2 = 0.0
    svc_pos = 0

    def next_service():
        nonlocal svc_pos
        if fixed_svc is not None and svc_pos < len(fixed_svc):
            v = float(fixed_svc[svc_pos])
            svc_pos += 1
            return v
        return math.exp(mu + sigma * float(rng.standard_normal()))

    def start(k, t, arr, cid):
        S = next_service()
        servers[k] = {"arr": arr, "id": cid, "start": t, "end": t + S, "total": S}
        if events is not None:
            events.append((t, "start", cid, k + 1))

    def server1_rule(t):
        """Server 1 rule. Returns the id of the customer started, or None."""
        if servers[0] is None and queue:
            arr, cid = queue.popleft()
            start(0, t, arr, cid)
            return cid
        return None

    def server2_check(t):
        """Server 2 rule (checked only when Server 2 frees or a customer joins the queue)."""
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            arr, cid = queue.popleft()
            start(1, t, arr, cid)

    # ---- event loop ----------------------------------------------------
    while True:
        cand = []
        if servers[0] is not None:
            cand.append(servers[0]["end"])
        if servers[1] is not None:
            cand.append(servers[1]["end"])
        if ai < len(arr_list):
            cand.append(arr_list[ai][0])
        if not cand:
            break
        t = min(cand)
        if t >= t1:
            break

        # 1. departures at t: Server 1 first, then Server 2; each followed by server rules
        for k in (0, 1):
            s = servers[k]
            if s is not None and s["end"] == t:
                servers[k] = None
                if events is not None:
                    events.append((t, "depart", s["id"], k + 1))
                if t >= t0:
                    y1_sum += t - s["arr"]
                    y1_n += 1
                if k == 1:
                    busy2 += min(t, t1) - max(s["start"], t0)
                server1_rule(t)
                if k == 1:
                    server2_check(t)

        # 2. arrivals at t, in order of arrival time then id
        while ai < len(arr_list) and arr_list[ai][0] == t:
            arr, cid = arr_list[ai]
            ai += 1
            in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if in_system >= CAPACITY:
                n_balk += 1
                if events is not None:
                    events.append((t, "balk", cid, None))
                continue
            if events is not None:
                events.append((t, "arrive", cid, None))
            queue.append((arr, cid))
            started = server1_rule(t)
            if started != cid:          # joined the queue and did not start on Server 1
                server2_check(t)

    # ---- outputs -------------------------------------------------------
    if servers[1] is not None:
        busy2 += t1 - max(servers[1]["start"], t0)
    span = t1 - t0
    y2 = busy2 / span if span > 0 else 0.0
    y1 = y1_sum / y1_n if y1_n > 0 else float("nan")

    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_state = {
            "queue": [a for a, _ in queue],
            "servers": [None, None],
            "ids": {"queue": [c for _, c in queue], "servers": [None, None]},
        }
        for k in (0, 1):
            s = servers[k]
            if s is None:
                continue
            end_state["servers"][k] = {
                "arr": s["arr"],
                "elapsed": t1 - s["start"],
                "total": s["total"],
            }
            end_state["ids"]["servers"][k] = s["id"]
        out["events"] = events
        out["state"] = end_state

    return out
