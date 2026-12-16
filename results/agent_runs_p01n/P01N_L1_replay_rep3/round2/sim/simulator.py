"""Discrete-event simulator of the two-server help desk (CLAUDE.md, System description).

Entry point: simulate_period(state, period, fixed, rng, params=None, t_start=0.0,
t_stop=30.0, record=False).

Times are minutes relative to the period start. Only sim/params.json is read,
once, at import time.
"""

import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8            # max customers in the system (queue + both servers)
S2_QUEUE_MIN = 3        # Server 2 starts only if at least this many are waiting (queue length incl. a just-joined customer, before removal)

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


class _Server:
    """A customer in service. Elapsed service at time t is e0 + (t - t0);
    the customer departs at t0 + (total - e0)."""

    __slots__ = ("cid", "arr", "e0", "t0", "total")

    def __init__(self, cid, arr, e0, t0, total):
        self.cid = cid
        self.arr = arr
        self.e0 = e0
        self.t0 = t0
        self.total = total

    def depart_time(self):
        return self.t0 + max(self.total - self.e0, 0.0)

    def elapsed(self, t):
        return self.e0 + (t - self.t0)


def _lognormal(rng, mu, sigma):
    return math.exp(mu + sigma * rng.standard_normal())


def _residual_total(elapsed, rng, mu, sigma):
    """Input model 3: full requirement S given S > elapsed, lognormal."""
    if elapsed <= 0.0:
        return _lognormal(rng, mu, sigma)
    lo = float(ndtr((math.log(elapsed) - mu) / sigma))
    u = rng.uniform(lo, 1.0)
    return math.exp(mu + sigma * float(ndtri(u)))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["mu"])
    sigma = float(p["sigma"])
    lam = float(p["lambda_per_min"][int(period)])

    fixed = fixed or {}
    fixed_arrivals = fixed.get("arrivals")
    fixed_service = fixed.get("service")

    t0 = float(t_start)
    t1 = float(t_stop)
    if t1 < t0:
        raise ValueError("t_stop must be >= t_start")

    # ---- ids of the input state -------------------------------------------
    queue_times = [float(a) for a in state["queue"]]
    in_ids = state.get("ids")
    if in_ids is None:
        q_ids = [-(i + 1) for i in range(len(queue_times))]
        s_ids = [-100, -101]
    else:
        q_ids = list(in_ids["queue"])
        s_ids = list(in_ids["servers"])

    queue = deque((q_ids[i], queue_times[i]) for i in range(len(queue_times)))

    # ---- servers at t_start (no start rule is applied here) ---------------
    servers = [None, None]
    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _residual_total(e, rng, mu, sigma)   # Store S as total
        servers[k] = _Server(s_ids[k], float(s["arr"]), e, t0, float(total))

    # ---- arrivals in [t_start, t_stop) ------------------------------------
    if fixed_arrivals is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arrivals)
                    if t0 <= float(a) < t1]
        arr_list.sort()     # time order; ties by customer id
    else:
        arr_list = []
        if lam > 0.0:
            t = t0
            i = 0
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t1:
                    break
                arr_list.append((t, i))
                i += 1

    # ---- bookkeeping -------------------------------------------------------
    events = [] if record else None
    n_balk = 0
    dep_sum = 0.0
    dep_n = 0
    busy2 = 0.0
    svc_ptr = 0
    next_arr = 0

    def draw_service():
        nonlocal svc_ptr
        if fixed_service is not None and svc_ptr < len(fixed_service):
            v = float(fixed_service[svc_ptr])
            svc_ptr += 1
            return v
        return _lognormal(rng, mu, sigma)

    def start(k, t):
        cid, arr = queue.popleft()
        total = draw_service()
        servers[k] = _Server(cid, arr, 0.0, t, total)
        if record:
            events.append((t, "start", cid, k + 1))

    def checks(t):
        # Server 1 start rule, then Server 2 start rule.
        if servers[0] is None and queue:
            start(0, t)
        if servers[1] is None and len(queue) >= S2_QUEUE_MIN:
            start(1, t)

    # ---- event loop --------------------------------------------------------
    while True:
        dep_t = None
        dep_k = None
        for k in (0, 1):                      # Server 1 before Server 2 on ties
            s = servers[k]
            if s is not None:
                d = s.depart_time()
                if dep_t is None or d < dep_t:
                    dep_t = d
                    dep_k = k
        arr_t = arr_list[next_arr][0] if next_arr < len(arr_list) else None

        if dep_t is not None and dep_t < t1 and (arr_t is None or dep_t <= arr_t):
            # Departures are processed before arrivals at the same instant.
            t = dep_t
            s = servers[dep_k]
            servers[dep_k] = None
            dep_sum += t - s.arr
            dep_n += 1
            if dep_k == 1:
                busy2 += t - s.t0
            if record:
                events.append((t, "depart", s.cid, dep_k + 1))
            checks(t)
        elif arr_t is not None and arr_t < t1:
            t, cid = arr_list[next_arr]
            next_arr += 1
            in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if in_system < CAPACITY:
                queue.append((cid, t))
                if record:
                    events.append((t, "arrive", cid, None))
            else:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            checks(t)
        else:
            break

    # ---- outputs -----------------------------------------------------------
    window = t1 - t0
    if servers[1] is not None:
        busy2 += t1 - servers[1].t0
    y1 = dep_sum / dep_n if dep_n > 0 else float("nan")
    y2 = busy2 / window if window > 0 else float("nan")

    out = {"y": (float(y1), float(y2)), "n_balk": int(n_balk)}
    if record:
        def srv_state(s):
            if s is None:
                return None
            return {"arr": s.arr, "elapsed": s.elapsed(t1), "total": s.total}

        out["events"] = events
        out["state"] = {
            "queue": [a for _, a in queue],
            "servers": [srv_state(servers[0]), srv_state(servers[1])],
            "ids": {
                "queue": [c for c, _ in queue],
                "servers": [None if s is None else s.cid for s in servers],
            },
        }
    return out
