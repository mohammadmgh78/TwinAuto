import json
import heapq
import math
import os
import numpy as np
from scipy.stats import norm

PERIOD_LEN = 30.0
CUTOFF = 3.0  # Standard customers waiting >= 3 min take priority (always 3 min)

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:
    _DEFAULT_PARAMS = None


def _poisson_arrivals(rate, rng):
    if rate <= 0:
        return []
    n = rng.poisson(rate * PERIOD_LEN)
    return sorted(rng.uniform(0.0, PERIOD_LEN, size=n).tolist())


def _sample_service(params, rng):
    return float(rng.lognormal(params["service_mu"], params["service_sigma"]))


def _sample_remaining(params, elapsed, rng):
    """Remaining service time of a lognormal duration given it exceeds `elapsed`."""
    mu, sigma = params["service_mu"], params["service_sigma"]
    if elapsed <= 0:
        return _sample_service(params, rng)
    z0 = (math.log(elapsed) - mu) / sigma
    tail = norm.sf(z0)
    if tail < 1e-12:
        return 1e-6
    u = rng.uniform(0.0, 1.0)
    z = norm.isf(u * tail)  # z > z0
    total = math.exp(mu + sigma * z)
    return max(total - elapsed, 0.0)


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}

    # Arrivals
    ap = fixed.get("arrivals_premium")
    if ap is None:
        ap = _poisson_arrivals(params["rate_premium"][period], rng)
    as_ = fixed.get("arrivals_standard")
    if as_ is None:
        as_ = _poisson_arrivals(params["rate_standard"][period], rng)
    fixed_service = fixed.get("service")
    svc_idx = [0]

    def next_service():
        if fixed_service is not None and svc_idx[0] < len(fixed_service):
            v = float(fixed_service[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _sample_service(params, rng)

    # Queues (FIFO per class; arrival order preserved)
    qP, qS = [], []
    for c in state.get("queue", []):
        (qP if c["cls"] == "P" else qS).append(float(c["arr"]))

    n_srv = len(state["servers"])
    free_at = [0.0] * n_srv
    busy = [False] * n_srv
    for i, s in enumerate(state["servers"]):
        if s is None:
            continue
        busy[i] = True
        if s.get("total") is not None:
            rem = max(float(s["total"]) - float(s["elapsed"]), 0.0)
        else:
            rem = _sample_remaining(params, float(s["elapsed"]), rng)
        free_at[i] = rem

    # Event list: (time, priority, seq, kind, data); departures before arrivals at ties
    events = []
    seq = 0
    for i in range(n_srv):
        if busy[i]:
            events.append((free_at[i], 0, seq, "dep", i)); seq += 1
    for t in ap:
        events.append((float(t), 1, seq, "arr", "P")); seq += 1
    for t in as_:
        events.append((float(t), 1, seq, "arr", "S")); seq += 1
    heapq.heapify(events)

    waits = {"P": [], "S": []}

    def choose(now):
        if qS and now - qS[0] >= CUTOFF - 1e-12:
            return "S", qS.pop(0)
        if qP:
            return "P", qP.pop(0)
        if qS:
            return "S", qS.pop(0)
        return None, None

    def dispatch(now):
        nonlocal seq
        while True:
            free = [i for i in range(n_srv) if not busy[i]]
            if not free or (not qP and not qS):
                return
            i = free[0]  # lowest-numbered free agent first
            cls, arr = choose(now)
            waits[cls].append(now - arr)
            busy[i] = True
            heapq.heappush(events, (now + next_service(), 0, seq, "dep", i)); seq += 1

    dispatch(0.0)
    while events:
        t, _, _, kind, data = heapq.heappop(events)
        if t >= PERIOD_LEN:
            break
        if kind == "dep":
            busy[data] = False
        else:
            (qP if data == "P" else qS).append(t)
        # process all simultaneous events before dispatching
        if events and events[0][0] == t:
            continue
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
