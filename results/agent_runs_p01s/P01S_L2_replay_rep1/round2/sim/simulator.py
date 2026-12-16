"""Discrete-event simulator of the two-server help desk.

Implements the Logic and Input models of CLAUDE.md, System description, exactly:
  - capacity 8 (waiting + in service); arrivals with N = 8 balk
  - Server 1 takes the head of the queue when idle and the queue is non-empty
  - Server 2 takes the head of the queue when idle and >= 3 are waiting
  - start rules checked after every departure and admitted arrival, S1 then S2
  - at one instant: departures (S1 then S2, each followed by start rules),
    then arrivals in order (each followed by start rules)
  - service is non-preemptive; requirement X ~ lognormal(mu, sigma) unless given
  - customers in service at t_start: remaining service drawn from the lognormal
    conditioned on X > e when the total is not given
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

CAPACITY = 8
S2_THRESHOLD = 3
PERIOD_END = 30.0

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


class _Cust:
    """A customer. start/total/depart are set once the customer is in service."""

    __slots__ = ("id", "arr", "start", "total", "depart")

    def __init__(self, cid, arr):
        self.id = cid
        self.arr = arr
        self.start = None
        self.total = None
        self.depart = None


def _lognormal_draw(rng, mu, sigma):
    return math.exp(mu + sigma * rng.standard_normal())


def _residual_total(e, mu, sigma, rng):
    """Total service X drawn from the lognormal conditioned on X > e (Input model 3)."""
    if e > 0.0:
        a = float(norm.cdf((math.log(e) - mu) / sigma))
    else:
        a = 0.0
    u = a + (1.0 - a) * rng.random()          # U uniform between F(e) and 1
    u = min(u, 1.0 - 1e-12)                    # guard against ppf(1) = inf
    x = math.exp(mu + sigma * float(norm.ppf(u)))  # X = F^-1(U)
    return max(x, e)                           # numerical guard: X >= e


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, from the given state.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["mu"])
    sigma = float(params["sigma"])
    t_start = float(t_start)
    t_stop = float(t_stop)
    if not 0.0 <= t_start <= t_stop:
        raise ValueError("need 0 <= t_start <= t_stop")

    ids_in = state.get("ids") or {}
    q_ids = ids_in.get("queue")
    s_ids = ids_in.get("servers")
    queue_arr = [float(a) for a in state["queue"]]
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(queue_arr))]
    if s_ids is None:
        s_ids = [-100, -101]
    if len(q_ids) != len(queue_arr):
        raise ValueError("ids['queue'] length differs from state['queue']")

    # ---- initial state ----------------------------------------------------
    queue = deque()
    for cid, a in zip(q_ids, queue_arr):
        queue.append(_Cust(int(cid), a))

    srv = [None, None]
    s2_intervals = []      # (start, depart) of every service on Server 2, for y2
    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        e = float(s["elapsed"])
        if e < 0.0:
            raise ValueError("negative elapsed service")
        total = s.get("total")
        if total is None:
            x = _residual_total(e, mu, sigma, rng)
        else:
            x = float(total)
        c = _Cust(int(s_ids[k]), float(s["arr"]))
        c.start = t_start - e
        c.total = x
        # remaining X - e; zero or negative (rounding) means departure at t_start
        c.depart = t_start + max(x - e, 0.0)
        srv[k] = c
        if k == 1:
            s2_intervals.append((c.start, c.depart))

    n_init = len(queue) + sum(1 for c in srv if c is not None)
    if n_init > CAPACITY:
        raise ValueError("initial state holds more than 8 customers")

    # ---- arrivals ---------------------------------------------------------
    arrivals = None
    if fixed is not None and fixed.get("arrivals") is not None:
        times = [float(a) for a in fixed["arrivals"]]
        arrivals = [(a, i) for i, a in enumerate(times) if t_start <= a < t_stop]
        arrivals.sort(key=lambda x: x[0])   # stable: ties keep list order
    else:
        lam = float(params["lambda_per_min"][int(period)])
        arrivals = []
        end = min(t_stop, PERIOD_END)
        if lam > 0.0:
            t = t_start
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= end:
                    break
                arrivals.append((t, len(arrivals)))

    # ---- service requirements for customers starting at/after t_start ------
    fixed_service = list((fixed or {}).get("service") or [])
    svc_ptr = 0

    def next_service():
        nonlocal svc_ptr
        if svc_ptr < len(fixed_service):
            x = float(fixed_service[svc_ptr])
            svc_ptr += 1
            return x
        return _lognormal_draw(rng, mu, sigma)

    # ---- recording and outputs -------------------------------------------
    events = []
    departed_times_in_system = []
    n_balk = 0

    def begin_service(k, c, t):
        x = next_service()
        c.start = t
        c.total = x
        c.depart = t + x
        srv[k] = c
        if k == 1:
            s2_intervals.append((c.start, c.depart))
        events.append((t, "start", c.id, k + 1))

    def apply_start_rules(t):
        # Server 1: idle and queue not empty -> head of queue
        if srv[0] is None and queue:
            begin_service(0, queue.popleft(), t)
        # Server 2: idle and at least 3 waiting -> head of queue
        if srv[1] is None and len(queue) >= S2_THRESHOLD:
            begin_service(1, queue.popleft(), t)

    def process_departure(k, t):
        c = srv[k]
        srv[k] = None
        events.append((t, "depart", c.id, k + 1))
        departed_times_in_system.append(t - c.arr)
        apply_start_rules(t)

    def process_arrival(a, cid):
        nonlocal n_balk
        n_in_system = len(queue) + sum(1 for c in srv if c is not None)
        if n_in_system >= CAPACITY:
            events.append((a, "balk", cid, None))
            n_balk += 1
        else:
            events.append((a, "arrive", cid, None))
            queue.append(_Cust(cid, a))
            apply_start_rules(a)

    # ---- event loop over [t_start, t_stop) --------------------------------
    ai = 0
    n_arr = len(arrivals)
    while True:
        dep_times = [c.depart for c in srv if c is not None]
        t_dep = min(dep_times) if dep_times else None
        t_arr = arrivals[ai][0] if ai < n_arr else None
        cands = [x for x in (t_dep, t_arr) if x is not None]
        if not cands:
            break
        t = min(cands)
        if t >= t_stop:
            break
        # departures due at t: Server 1 first, then Server 2
        for k in (0, 1):
            c = srv[k]
            if c is not None and c.depart == t:
                process_departure(k, t)
        # arrivals due at t, in order of arrival
        while ai < n_arr and arrivals[ai][0] == t:
            a, cid = arrivals[ai]
            ai += 1
            process_arrival(a, cid)

    # ---- outputs ----------------------------------------------------------
    y1 = float(np.mean(departed_times_in_system)) if departed_times_in_system else float("nan")
    window = t_stop - t_start
    busy2 = 0.0
    for st, dep in s2_intervals:
        busy2 += max(0.0, min(dep, t_stop) - max(st, t_start))
    y2 = busy2 / window if window > 0 else float("nan")

    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        out["events"] = events
        out["state"] = {
            "queue": [c.arr for c in queue],
            "servers": [
                None if c is None else
                {"arr": c.arr, "elapsed": t_stop - c.start, "total": c.total}
                for c in srv
            ],
            "ids": {
                "queue": [c.id for c in queue],
                "servers": [None if c is None else c.id for c in srv],
            },
        }
    return out
