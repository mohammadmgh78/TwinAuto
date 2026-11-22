"""Discrete-event simulation of one 30-minute period of the call center."""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _sample_service(rng, params):
    return float(math.exp(params["service_mu"] + params["service_sigma"] * rng.standard_normal()))


def _sample_residual(rng, params, elapsed):
    """Remaining service time of a lognormal call that has already lasted `elapsed`."""
    mu, sig = params["service_mu"], params["service_sigma"]
    if elapsed is None or elapsed <= 0:
        return _sample_service(rng, params)
    z0 = (math.log(elapsed) - mu) / sig
    p0 = float(ndtr(z0))
    u = rng.uniform()
    p = p0 + u * (1.0 - p0)
    if p >= 1.0 - 1e-15:
        # far tail: approximate via small exponential-ish overshoot
        total = elapsed * (1.0 + sig / max(z0, 1.0) * rng.exponential())
    else:
        total = math.exp(mu + sig * float(ndtri(p)))
    return max(total - elapsed, 0.0)


def _poisson_times(rng, rate, length):
    n = rng.poisson(rate * length) if rate > 0 else 0
    return np.sort(rng.uniform(0.0, length, size=n)).tolist()


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    L = float(params.get("period_len", 30.0))
    T = params.get("std_threshold", None)
    fixed = fixed or {}

    # ---- arrivals ----
    arr_p = fixed.get("arrivals_premium")
    if arr_p is None:
        arr_p = _poisson_times(rng, params["arrival_rate_premium"][period], L)
    arr_s = fixed.get("arrivals_standard")
    if arr_s is None:
        arr_s = _poisson_times(rng, params["arrival_rate_standard"][period], L)
    arrivals = sorted([(float(a), "P") for a in arr_p] + [(float(a), "S") for a in arr_s])

    svc_fixed = list(fixed.get("service") or [])
    svc_idx = 0

    # ---- initial state ----
    queue = [(float(c["arr"]), c["cls"]) for c in state.get("queue", [])]
    servers = state.get("servers", [None, None, None])
    n_srv = max(len(servers), int(params.get("n_servers", 3)))
    free_at = [None] * n_srv  # completion time, None if idle
    for i, s in enumerate(servers):
        if s is None:
            continue
        elapsed = float(s.get("elapsed") or 0.0)
        if s.get("total") is not None:
            rem = max(float(s["total"]) - elapsed, 0.0)
        else:
            rem = _sample_residual(rng, params, elapsed)
        free_at[i] = rem

    waits = {"P": [], "S": []}

    def pick():
        # FIFO within class; Premium first unless oldest Standard has waited >= T
        iP = next((k for k, c in enumerate(queue) if c[1] == "P"), None)
        iS = next((k for k, c in enumerate(queue) if c[1] == "S"), None)
        if iP is None:
            return iS
        if iS is None:
            return iP
        if T is not None and (now - queue[iS][0]) >= T:
            return iS
        return iP

    def dispatch():
        nonlocal svc_idx
        while queue:
            idle = [i for i in range(n_srv) if free_at[i] is None]
            if not idle:
                return
            k = pick()
            a, cls = queue.pop(k)
            waits[cls].append(now - a)
            if svc_idx < len(svc_fixed):
                d = float(svc_fixed[svc_idx])
            else:
                d = _sample_service(rng, params)
            svc_idx += 1
            free_at[idle[0]] = now + d

    now = 0.0
    dispatch()  # in case the given state has idle servers and a queue
    ai = 0
    while True:
        busy = [(t, i) for i, t in enumerate(free_at) if t is not None]
        t_dep, i_dep = min(busy) if busy else (math.inf, -1)
        t_arr = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t_next = min(t_dep, t_arr)
        if t_next >= L:
            break
        now = t_next
        if t_dep <= t_arr:
            free_at[i_dep] = None
        else:
            queue.append(arrivals[ai])
            ai += 1
        dispatch()

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
