"""Discrete-event simulation of one 30-minute period of the call center.

3 agents, single queue, two classes (P = Premium, S = Standard), strict
non-preemptive priority for Premium, FCFS within class, lowest-numbered free
agent takes the call.
Exception found in the event log: a Standard customer who has already waited
at least `standard_aging_threshold` minutes (5) is served ahead of Premium.
"""
import heapq
import json
import math
import os

import numpy as np
from scipy import stats

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

N_SERVERS = 3


def _sample_service(rng, sp):
    return float(math.exp(sp["mu"] + sp["sigma"] * rng.standard_normal()))


def _sample_remaining(rng, sp, elapsed):
    """Remaining service time of a lognormal given it already exceeds `elapsed`."""
    e = max(float(elapsed), 0.0)
    if e <= 0:
        return _sample_service(rng, sp)
    z0 = (math.log(e) - sp["mu"]) / sp["sigma"]
    tail0 = stats.norm.sf(z0)
    u = rng.random()
    if tail0 < 1e-300:
        z = z0 + 1e-6
    else:
        z = stats.norm.isf(u * tail0)  # draw from Z | Z > z0
        z = max(z, z0)
    total = math.exp(sp["mu"] + sp["sigma"] * z)
    return max(total - e, 0.0)


def _sample_arrivals(rng, rate, T):
    if rate <= 0:
        return []
    n = rng.poisson(rate * T)
    return sorted(rng.uniform(0.0, T, size=n).tolist())


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    if params is None:
        params = _DEFAULT_PARAMS
    T = float(params.get("period_length", 30.0))
    sp = params["service"]
    fixed = fixed or {}
    thr = params.get("standard_aging_threshold")
    period = int(period)

    # ---- arrivals
    arr = {}
    for cls, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
        given = fixed.get(key)
        if given is not None:
            arr[cls] = sorted(float(a) for a in given)
        else:
            arr[cls] = _sample_arrivals(rng, params["arrival_rate"][cls][period], T)

    fixed_service = list(fixed.get("service") or []) if fixed.get("service") is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(fixed_service):
            v = float(fixed_service[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _sample_service(rng, sp)

    # ---- event list: (time, type_order, seq, kind, payload)
    # departures processed before arrivals at identical times
    events = []
    seq = 0
    for cls in ("P", "S"):
        for a in arr[cls]:
            events.append((a, 1, seq, "arr", cls))
            seq += 1

    busy = [False] * N_SERVERS
    servers_in = (state or {}).get("servers") or [None] * N_SERVERS
    for i in range(N_SERVERS):
        s = servers_in[i] if i < len(servers_in) else None
        if s is None:
            continue
        busy[i] = True
        elapsed = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is not None:
            rem = max(float(tot) - elapsed, 0.0)
        else:
            rem = _sample_remaining(rng, sp, elapsed)
        events.append((rem, 0, seq, "dep", i))
        seq += 1
    heapq.heapify(events)

    qP, qS = [], []  # arrival times, FCFS
    for c in (state or {}).get("queue") or []:
        (qP if c["cls"] == "P" else qS).append(float(c["arr"]))

    waits = {"P": [], "S": []}

    def start(i, t, cls, a):
        nonlocal seq
        busy[i] = True
        waits[cls].append(t - a)
        heapq.heappush(events, (t + next_service(), 0, seq, "dep", i))
        seq += 1

    def dispatch(t):
        for i in range(N_SERVERS):
            if busy[i]:
                continue
            if qS and thr is not None and t - qS[0] >= thr - 1e-12:
                start(i, t, "S", qS.pop(0))
            elif qP:
                start(i, t, "P", qP.pop(0))
            elif qS:
                start(i, t, "S", qS.pop(0))
            else:
                break

    dispatch(0.0)
    while events:
        t, _, _, kind, x = heapq.heappop(events)
        if t >= T:
            break
        if kind == "dep":
            busy[x] = False
        else:
            (qP if x == "P" else qS).append(t)
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
