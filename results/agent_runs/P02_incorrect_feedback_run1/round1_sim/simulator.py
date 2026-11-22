"""Discrete-event simulator of one 30-minute period of the call center.

Three identical agents, one queue, two classes (Premium 'P', Standard 'S'),
non-preemptive priority for Premium except that a Standard customer who has
waited >= standard_wait_threshold minutes (estimated ~5) jumps ahead; FCFS within class, lowest-numbered
free agent takes the call. Inputs (arrivals per class, service durations) are
either fixed to history or drawn from the fitted model in params.
"""
import json
import math
import os
import heapq

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None
try:
    with open(os.path.join(_HERE, "params.json")) as f:
        _DEFAULT_PARAMS = json.load(f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- input models
def _sample_arrivals(rate_per_min, rng):
    """Homogeneous Poisson arrivals over [0, PERIOD_LEN)."""
    n = rng.poisson(rate_per_min * PERIOD_LEN)
    return np.sort(rng.uniform(0.0, PERIOD_LEN, size=n)).tolist()


def _sample_service(sp, rng):
    """Fresh service duration."""
    return float(math.exp(sp["mu"] + sp["sigma"] * rng.standard_normal()))


def _sample_remaining(sp, elapsed, rng):
    """Remaining service time given that `elapsed` minutes were already received."""
    mu, sigma = sp["mu"], sp["sigma"]
    if elapsed <= 0:
        return _sample_service(sp, rng)
    z0 = (math.log(elapsed) - mu) / sigma
    p0 = float(ndtr(z0))
    u = p0 + (1.0 - p0) * rng.uniform()
    if u >= 1.0 - 1e-15:  # extreme tail: fall back to a small residual
        u = 1.0 - 1e-15
    z = float(ndtri(u))
    total = math.exp(mu + sigma * z)
    return max(total - elapsed, 1e-9)


# ---------------------------------------------------------------- simulation
def simulate_period(state, period, fixed, rng, params=None):
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("no params given and sim/params.json not found")
    fixed = fixed or {}
    sp = params["service"]
    # Premium has priority, unless the Standard customer at the head of the
    # queue has already waited at least `thr` minutes (then it is served first).
    thr = params.get("standard_wait_threshold")
    thr = float("inf") if thr is None else float(thr)

    arr_p = fixed.get("arrivals_premium")
    arr_s = fixed.get("arrivals_standard")
    if arr_p is None:
        arr_p = _sample_arrivals(params["arrival_rate_premium"][period], rng)
    if arr_s is None:
        arr_s = _sample_arrivals(params["arrival_rate_standard"][period], rng)
    fixed_service = list(fixed.get("service") or [])
    svc_idx = 0

    def next_service():
        nonlocal svc_idx
        if svc_idx < len(fixed_service):
            s = float(fixed_service[svc_idx])
        else:
            s = _sample_service(sp, rng)
        svc_idx += 1
        return s

    # queues per class (FCFS): store arrival times
    qP, qS = [], []
    for c in state.get("queue", []):
        (qP if c["cls"] == "P" else qS).append(float(c["arr"]))
    qpi = qsi = 0  # head indices

    n_servers = len(state["servers"])
    busy = [False] * n_servers
    events = []  # (time, order, kind, data)
    seq = 0
    for i, s in enumerate(state["servers"]):
        if s is None:
            continue
        busy[i] = True
        if s.get("total") is not None:
            rem = max(float(s["total"]) - float(s["elapsed"]), 0.0)
        else:
            rem = _sample_remaining(sp, float(s["elapsed"]), rng)
        heapq.heappush(events, (rem, 0, seq, "dep", i))
        seq += 1
    for a in arr_p:
        heapq.heappush(events, (float(a), 1, seq, "arr", "P"))
        seq += 1
    for a in arr_s:
        heapq.heappush(events, (float(a), 1, seq, "arr", "S"))
        seq += 1

    waits = {"P": [], "S": []}

    def dispatch(t):
        nonlocal qpi, qsi, seq
        for i in range(n_servers):
            if busy[i]:
                continue
            s_overdue = qsi < len(qS) and (t - qS[qsi]) >= thr
            if qpi < len(qP) and not s_overdue:
                a = qP[qpi]; qpi += 1; cls = "P"
            elif qsi < len(qS):
                a = qS[qsi]; qsi += 1; cls = "S"
            else:
                return
            waits[cls].append(t - a)
            busy[i] = True
            heapq.heappush(events, (t + next_service(), 0, seq, "dep", i))
            seq += 1

    dispatch(0.0)
    while events:
        t, _, _, kind, data = heapq.heappop(events)
        if t >= PERIOD_LEN:
            break
        if kind == "dep":
            busy[data] = False
        else:
            (qP if data == "P" else qS).append(t)
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
