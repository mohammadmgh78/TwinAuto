"""Discrete-event simulation of one 30-minute period of the call center."""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0
_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except OSError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _draw_service(rng, p):
    return float(math.exp(p["service_mu"] + p["service_sigma"] * rng.standard_normal()))


def _draw_remaining(rng, p, elapsed):
    """Remaining service time of a lognormal duration given it exceeds `elapsed`."""
    if elapsed <= 0:
        return _draw_service(rng, p)
    mu, sig = p["service_mu"], p["service_sigma"]
    z0 = (math.log(elapsed) - mu) / sig
    f0 = float(ndtr(z0))
    u = f0 + (1.0 - f0) * rng.random()
    u = min(max(u, 1e-300), 1 - 1e-16)
    z = float(ndtri(u))
    z = max(z, z0)
    total = math.exp(mu + sig * z)
    return max(total - elapsed, 0.0)


def _poisson_times(rng, rate):
    n = rng.poisson(rate * PERIOD_LEN)
    return np.sort(rng.uniform(0.0, PERIOD_LEN, n)).tolist()


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    p = params if params is not None else _DEFAULT_PARAMS
    thr = p.get("standard_threshold", 5.0)
    fixed = fixed or {}

    # --- arrivals ---
    aP = fixed.get("arrivals_premium")
    aS = fixed.get("arrivals_standard")
    if aP is None:
        aP = _poisson_times(rng, p["rate_P"][period])
    if aS is None:
        aS = _poisson_times(rng, p["rate_S"][period])
    arrivals = sorted([(float(a), "P") for a in aP] + [(float(a), "S") for a in aS],
                      key=lambda x: x[0])

    svc_fixed = fixed.get("service")
    svc_fixed = list(svc_fixed) if svc_fixed is not None else []
    svc_idx = 0

    # --- initial state ---
    queue = [(float(c["arr"]), c["cls"]) for c in state.get("queue", [])]
    servers = state.get("servers", [None, None, None])
    n_srv = len(servers)
    free_at = [None] * n_srv  # departure time if busy, else None
    for k, s in enumerate(servers):
        if s is None:
            continue
        if s.get("total") is not None:
            rem = max(float(s["total"]) - float(s.get("elapsed", 0.0)), 0.0)
        else:
            rem = _draw_remaining(rng, p, float(s.get("elapsed", 0.0)))
        free_at[k] = rem

    waits = {"P": [], "S": []}
    t = 0.0
    ai = 0
    n_arr = len(arrivals)

    while True:
        # assign idle servers (lowest index first) to waiting customers
        for k in range(n_srv):
            if free_at[k] is not None or not queue:
                continue
            # choose customer
            idx = None
            oldest_S = None
            first_P = None
            for j, (a, c) in enumerate(queue):
                if c == "S" and oldest_S is None:
                    oldest_S = j
                elif c == "P" and first_P is None:
                    first_P = j
                if oldest_S is not None and first_P is not None:
                    break
            if oldest_S is not None and (first_P is None or t - queue[oldest_S][0] >= thr):
                idx = oldest_S
            else:
                idx = first_P
            a, c = queue.pop(idx)
            if t < PERIOD_LEN:
                waits[c].append(t - a)
            if svc_idx < len(svc_fixed):
                d = float(svc_fixed[svc_idx])
                svc_idx += 1
            else:
                d = _draw_service(rng, p)
            free_at[k] = t + d

        # next event
        next_arr = arrivals[ai][0] if ai < n_arr else math.inf
        busy = [f for f in free_at if f is not None]
        next_dep = min(busy) if busy else math.inf
        t_next = min(next_arr, next_dep)
        if t_next >= PERIOD_LEN:
            break
        t = t_next
        if next_dep <= next_arr:
            for k in range(n_srv):
                if free_at[k] is not None and free_at[k] <= t:
                    free_at[k] = None
        else:
            queue.append(arrivals[ai])
            ai += 1

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
