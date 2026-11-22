"""Discrete-event simulation of one 30-minute period of the call center.

Three agents, one queue, two classes (P = Premium, S = Standard), non-preemptive.
Dispatch rule when an agent (lowest-numbered free first) takes a customer:
  1. longest-waiting Standard if it has waited >= 3 minutes;
  2. otherwise longest-waiting Premium;
  3. otherwise longest-waiting Standard.
Service times: lognormal (same for both classes). Arrivals: Poisson, rate per period.
"""
import heapq
import json
import math
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

CUTOFF = 3.0          # minutes, always (as specified)
N_AGENTS = 3
PERIOD_LEN = 30.0


def _sample_service(rng, mu, sigma):
    return float(np.exp(mu + sigma * rng.standard_normal()))


def _sample_remaining(rng, mu, sigma, elapsed):
    """Remaining service time of a lognormal service given it has lasted `elapsed`."""
    if elapsed is None or elapsed <= 0:
        return _sample_service(rng, mu, sigma)
    z0 = (math.log(elapsed) - mu) / sigma
    tail = norm.sf(z0)
    if tail < 1e-300:
        return 1e-9
    u = rng.random()
    # sample z from standard normal truncated to (z0, inf)
    z = norm.isf(u * tail)
    s = math.exp(mu + sigma * z)
    return max(s - elapsed, 1e-9)


def _arrivals(rng, rate, length):
    n = rng.poisson(rate * length)
    return np.sort(rng.uniform(0.0, length, size=n)).tolist()


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("No parameters: run sim/fit.py to create sim/params.json")
    fixed = fixed or {}
    T = float(params.get("period_length", PERIOD_LEN))
    mu = float(params["service_mu"])
    sigma = float(params["service_sigma"])

    # --- arrivals ---
    arr_p = fixed.get("arrivals_premium")
    if arr_p is None:
        arr_p = _arrivals(rng, params["rate_premium"][period], T)
    arr_s = fixed.get("arrivals_standard")
    if arr_s is None:
        arr_s = _arrivals(rng, params["rate_standard"][period], T)
    fixed_service = list(fixed.get("service") or [])
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(fixed_service):
            s = float(fixed_service[svc_idx[0]])
            svc_idx[0] += 1
            return s
        return _sample_service(rng, mu, sigma)

    # --- initial state ---
    queue_p = []  # arrival times, FIFO within class
    queue_s = []
    for c in state.get("queue", []) or []:
        (queue_p if c["cls"] == "P" else queue_s).append(float(c["arr"]))
    queue_p.sort()
    queue_s.sort()

    servers = list(state.get("servers", [None] * N_AGENTS))
    servers += [None] * (N_AGENTS - len(servers))
    free_at = [0.0] * N_AGENTS   # time each agent becomes free
    busy = [False] * N_AGENTS
    events = []  # (time, order, kind, data)
    seq = 0
    for i, s in enumerate(servers[:N_AGENTS]):
        if s is None:
            continue
        e = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is not None:
            rem = max(float(tot) - e, 0.0)
        else:
            rem = _sample_remaining(rng, mu, sigma, e)
        busy[i] = True
        heapq.heappush(events, (rem, 0, seq, "dep", i))
        seq += 1
    # departures (order 0) before arrivals (order 1) at equal times
    for a in arr_p:
        heapq.heappush(events, (float(a), 1, seq, "arr", "P"))
        seq += 1
    for a in arr_s:
        heapq.heappush(events, (float(a), 1, seq, "arr", "S"))
        seq += 1

    waits = {"P": [], "S": []}

    def dispatch(t):
        nonlocal seq
        for i in range(N_AGENTS):
            if busy[i]:
                continue
            if not queue_p and not queue_s:
                return
            if queue_s and t - queue_s[0] >= CUTOFF - 1e-12:
                cls, a = "S", queue_s.pop(0)
            elif queue_p:
                cls, a = "P", queue_p.pop(0)
            else:
                cls, a = "S", queue_s.pop(0)
            waits[cls].append(t - a)
            busy[i] = True
            heapq.heappush(events, (t + next_service(), 0, seq, "dep", i))
            seq += 1

    dispatch(0.0)
    while events:
        t, _, _, kind, data = heapq.heappop(events)
        if t >= T:
            break
        if kind == "dep":
            busy[data] = False
        else:
            (queue_p if data == "P" else queue_s).append(t)
        # process all events at the same instant before dispatching
        while events and events[0][0] == t:
            _, _, _, k2, d2 = heapq.heappop(events)
            if k2 == "dep":
                busy[d2] = False
            else:
                (queue_p if d2 == "P" else queue_s).append(t)
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
