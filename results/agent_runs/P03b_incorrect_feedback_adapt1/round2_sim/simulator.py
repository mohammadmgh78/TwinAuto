"""Discrete-event simulation of one 30-minute period of the call center."""
import heapq
import json
import math
import os

import numpy as np
from scipy.stats import norm

PERIOD_LEN = 30.0
N_SERVERS = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except Exception:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _poisson_times(rate, rng):
    if rate <= 0:
        return []
    n = rng.poisson(rate * PERIOD_LEN)
    return sorted(rng.uniform(0.0, PERIOD_LEN, size=n).tolist())


def _sample_service(params, rng):
    return float(rng.lognormal(params["service_mu"], params["service_sigma"]))


def _remaining_service(elapsed, params, rng):
    mu, sigma = params["service_mu"], params["service_sigma"]
    if elapsed <= 0:
        return _sample_service(params, rng)
    z0 = (math.log(elapsed) - mu) / sigma
    p0 = norm.cdf(z0)
    u = p0 + (1.0 - p0) * rng.random()
    u = min(max(u, 1e-15), 1 - 1e-15)
    if p0 > 1 - 1e-12:
        total = elapsed * (1.0 + 1e-6)
    else:
        total = math.exp(mu + sigma * norm.ppf(u))
    return max(total - elapsed, 0.0)


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    if params.get("cutoff_dist") == "uniform":
        # cutoff is fixed within a day but varies between days; the day is unknown here
        cutoff = float(rng.uniform(params["cutoff_lo"], params["cutoff_hi"]))
    else:
        cutoff = float(params.get("cutoff", 3.0))

    # arrivals
    ap = fixed.get("arrivals_premium")
    if ap is None:
        ap = _poisson_times(params["rate_premium"][period], rng)
    as_ = fixed.get("arrivals_standard")
    if as_ is None:
        as_ = _poisson_times(params["rate_standard"][period], rng)
    arrivals = [(float(t), "P") for t in ap] + [(float(t), "S") for t in as_]
    arrivals.sort(key=lambda x: x[0])

    svc_list = fixed.get("service")
    svc_list = list(svc_list) if svc_list is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_list):
            v = float(svc_list[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _sample_service(params, rng)

    # queues per class (arrival times), FIFO
    q_p, q_s = [], []
    for c in state.get("queue", []):
        (q_p if c["cls"] == "P" else q_s).append(float(c["arr"]))
    q_p.sort()
    q_s.sort()

    busy_until = [None] * N_SERVERS
    for i, s in enumerate(state.get("servers", [None] * N_SERVERS)[:N_SERVERS]):
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0))
        tot = s.get("total")
        if tot is not None:
            rem = max(float(tot) - e, 0.0)
        else:
            rem = _remaining_service(e, params, rng)
        busy_until[i] = rem

    waits = {"P": [], "S": []}

    def pick(t):
        if q_s and t - q_s[0] >= cutoff - 1e-12:
            return "S", q_s.pop(0)
        if q_p:
            return "P", q_p.pop(0)
        if q_s:
            return "S", q_s.pop(0)
        return None

    def assign(t):
        # lowest-numbered free agent first
        for i in range(N_SERVERS):
            if busy_until[i] is None and (q_p or q_s):
                cls, a = pick(t)
                waits[cls].append(t - a)
                busy_until[i] = t + next_service()

    t = 0.0
    assign(0.0)
    ai = 0
    while True:
        # next departure
        dep_t, dep_i = math.inf, None
        for i in range(N_SERVERS):
            if busy_until[i] is not None and busy_until[i] < dep_t:
                dep_t, dep_i = busy_until[i], i
        arr_t = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t = min(dep_t, arr_t)
        if t >= PERIOD_LEN:
            break
        if dep_t <= arr_t:
            # free all servers finishing at this time
            for i in range(N_SERVERS):
                if busy_until[i] is not None and busy_until[i] <= dep_t:
                    busy_until[i] = None
            assign(t)
        else:
            tt, cls = arrivals[ai]
            ai += 1
            (q_p if cls == "P" else q_s).append(tt)
            assign(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
