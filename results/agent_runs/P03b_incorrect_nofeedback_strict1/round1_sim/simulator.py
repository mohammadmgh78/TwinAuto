"""Discrete-event simulation of one 30-minute period of the call center.

Three agents, one queue, Premium (P) and Standard (S) customers, non-preemptive
lognormal service. When an agent becomes free (lowest-numbered free agent first)
it takes: (1) the longest-waiting Standard customer if it has waited >= 3 min,
(2) else the longest-waiting Premium customer, (3) else the longest-waiting
Standard customer.
"""
import heapq
import json
import math
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

CUTOFF = 3.0  # minutes, fixed by the system description
N_AGENTS = 3


def _sample_service(rng, mu, sigma):
    return float(rng.lognormal(mu, sigma))


def _sample_remaining(rng, mu, sigma, elapsed):
    """Remaining service time of a lognormal given it already exceeded `elapsed`."""
    if elapsed <= 0:
        return _sample_service(rng, mu, sigma)
    z0 = (math.log(elapsed) - mu) / sigma
    p0 = norm.cdf(z0)
    u = p0 + (1.0 - p0) * rng.random()
    if u >= 1.0 - 1e-15:
        # extreme tail: fall back to survival-function inversion
        q = (1.0 - p0) * (1.0 - rng.random())
        z = norm.isf(max(q, 1e-300))
    else:
        z = norm.ppf(u)
    total = math.exp(mu + sigma * max(z, z0))
    return max(total - elapsed, 0.0)


def _poisson_times(rng, rate, length):
    if rate <= 0:
        return []
    n = rng.poisson(rate * length)
    return sorted(rng.uniform(0.0, length, size=n).tolist())


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("No parameters: run sim/fit.py to create sim/params.json")
    fixed = fixed or {}
    T = float(params.get("period_length", 30.0))
    mu = float(params["service_mu"])
    sigma = float(params["service_sigma"])
    p = int(period)

    # --- arrivals ---
    arr_p = fixed.get("arrivals_premium")
    if arr_p is None:
        arr_p = _poisson_times(rng, params["rate_premium"][p], T)
    arr_s = fixed.get("arrivals_standard")
    if arr_s is None:
        arr_s = _poisson_times(rng, params["rate_standard"][p], T)
    fixed_service = fixed.get("service")
    svc_idx = 0

    # waiting lines per class, FIFO by arrival time (initial queue is in arrival order)
    q = {"P": [], "S": []}
    for c in state.get("queue", []) or []:
        q[c["cls"]].append(float(c["arr"]))
    q["P"].sort()
    q["S"].sort()
    qpos = {"P": 0, "S": 0}

    waits = {"P": [], "S": []}
    busy = [False] * N_AGENTS

    # event heap: (time, priority, seq, kind, data); departures before arrivals at equal times
    events = []
    seq = 0
    servers = list(state.get("servers", [None] * N_AGENTS)) + [None] * N_AGENTS
    for i in range(N_AGENTS):
        s = servers[i]
        if s is None:
            continue
        busy[i] = True
        elapsed = float(s.get("elapsed", 0.0) or 0.0)
        if s.get("total") is not None:
            rem = max(float(s["total"]) - elapsed, 0.0)
        else:
            rem = _sample_remaining(rng, mu, sigma, elapsed)
        heapq.heappush(events, (rem, 0, seq, "dep", i)); seq += 1
    for a in arr_p:
        heapq.heappush(events, (float(a), 1, seq, "arr", "P")); seq += 1
    for a in arr_s:
        heapq.heappush(events, (float(a), 1, seq, "arr", "S")); seq += 1

    def next_service():
        nonlocal svc_idx
        if fixed_service is not None and svc_idx < len(fixed_service):
            d = float(fixed_service[svc_idx])
            svc_idx += 1
            return d
        return _sample_service(rng, mu, sigma)

    def pick(t):
        hasP = qpos["P"] < len(q["P"])
        hasS = qpos["S"] < len(q["S"])
        if hasS and t - q["S"][qpos["S"]] >= CUTOFF:
            return "S"
        if hasP:
            return "P"
        if hasS:
            return "S"
        return None

    def dispatch(t):
        nonlocal seq
        for i in range(N_AGENTS):
            if busy[i]:
                continue
            cls = pick(t)
            if cls is None:
                return
            a = q[cls][qpos[cls]]
            qpos[cls] += 1
            waits[cls].append(t - a)
            busy[i] = True
            heapq.heappush(events, (t + next_service(), 0, seq, "dep", i)); seq += 1

    dispatch(0.0)
    while events:
        t, _, _, kind, data = events[0]
        if t >= T:
            break
        heapq.heappop(events)
        if kind == "dep":
            busy[data] = False
        else:
            q[data].append(t)
        # process all events at the same instant before dispatching
        if events and events[0][0] == t:
            continue
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
