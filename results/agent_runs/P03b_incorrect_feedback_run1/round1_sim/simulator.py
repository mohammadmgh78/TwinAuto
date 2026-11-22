"""Discrete-event simulator of the 3-agent, 2-class call center (one 30-min period).

Dispatch rule (non-preemptive, lowest-numbered free agent first): when an agent
is free it takes the longest-waiting Standard customer if that customer has
waited at least the cutoff, otherwise the longest-waiting Premium customer,
otherwise the longest-waiting Standard customer.

The event log shows the cutoff is constant within a day but differs between
days (3-6.5 min), not a fixed 3 minutes. The simulator does not know the day,
so it draws the cutoff once per simulated period from the fitted day-level
distribution (Uniform(cutoff_low, cutoff_high)).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json")) as _f:
    _DEFAULT_PARAMS = json.load(_f)

PERIOD_LEN = 30.0


def _nhpp_arrivals(rate, rng, T=PERIOD_LEN):
    n = rng.poisson(rate * T)
    return np.sort(rng.uniform(0.0, T, size=n)).tolist()


def _draw_cutoff(params, rng):
    lo = float(params.get("cutoff_low", 3.0))
    hi = float(params.get("cutoff_high", lo))
    if hi <= lo:
        return lo
    return float(rng.uniform(lo, hi))


def _residual_service(elapsed, mu, sigma, rng):
    """Remaining service time of a lognormal call given it has lasted `elapsed`."""
    if elapsed <= 0:
        return float(np.exp(mu + sigma * rng.standard_normal()))
    z0 = (math.log(elapsed) - mu) / sigma
    sf0 = float(ndtr(-z0))  # P(X > elapsed)
    u = rng.uniform()
    if sf0 < 1e-12:
        # extremely long call: essentially done right away (tiny exponential tail)
        return float(rng.exponential(0.1))
    # X = F^{-1}(F(e) + u*(1-F(e))) computed via the survival side for stability
    z = -float(ndtri(sf0 * (1.0 - u)))
    x = math.exp(mu + sigma * z)
    return max(x - elapsed, 0.0)


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    T = float(params.get("period_length", PERIOD_LEN))
    mu = float(params["service_lognorm_mu"])
    sigma = float(params["service_lognorm_sigma"])
    fixed = fixed or {}

    # --- arrivals -------------------------------------------------------
    ap = fixed.get("arrivals_premium")
    if ap is None:
        ap = _nhpp_arrivals(params["rate_premium"][period], rng, T)
    as_ = fixed.get("arrivals_standard")
    if as_ is None:
        as_ = _nhpp_arrivals(params["rate_standard"][period], rng, T)
    arrivals = sorted([(float(t), "P") for t in ap] + [(float(t), "S") for t in as_])

    # --- service durations for customers starting in this period ---------
    svc_fixed = list(fixed.get("service") or [])
    svc_idx = [0]

    def next_service():
        i = svc_idx[0]
        svc_idx[0] += 1
        if i < len(svc_fixed):
            return float(svc_fixed[i])
        return float(np.exp(mu + sigma * rng.standard_normal()))

    cutoff = _draw_cutoff(params, rng)

    # --- initial state ---------------------------------------------------
    queue = [(float(c["arr"]), c["cls"]) for c in state.get("queue", [])]
    servers = []  # departure time or None
    for s in state.get("servers", [None, None, None]):
        if s is None:
            servers.append(None)
        else:
            e = float(s.get("elapsed", 0.0) or 0.0)
            tot = s.get("total")
            if tot is not None:
                rem = max(float(tot) - e, 0.0)
            else:
                rem = _residual_service(e, mu, sigma, rng)
            servers.append(rem)

    waits = {"P": [], "S": []}

    def dispatch(t):
        while queue:
            free = [i for i, d in enumerate(servers) if d is None]
            if not free:
                return
            i = free[0]
            s_idx = next((k for k, c in enumerate(queue) if c[1] == "S"), None)
            p_idx = next((k for k, c in enumerate(queue) if c[1] == "P"), None)
            if s_idx is not None and t - queue[s_idx][0] >= cutoff:
                k = s_idx
            elif p_idx is not None:
                k = p_idx
            else:
                k = s_idx
            arr, cls = queue.pop(k)
            waits[cls].append(t - arr)
            servers[i] = t + next_service()

    t = 0.0
    ai = 0
    dispatch(t)
    while True:
        # next departure
        dep_t, dep_i = math.inf, None
        for i, d in enumerate(servers):
            if d is not None and d < dep_t:
                dep_t, dep_i = d, i
        arr_t = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t = min(dep_t, arr_t)
        if t >= T:
            break
        if dep_t <= arr_t:
            servers[dep_i] = None
        else:
            queue.append(arrivals[ai])
            ai += 1
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
