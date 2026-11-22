"""Discrete-event simulation of one 30-minute period of the call center.

Three agents, one queue, two classes (P = Premium, S = Standard), non-preemptive
service. Dispatch when an agent frees (lowest-numbered free agent first):
  1. longest-waiting Standard if it has waited >= threshold (5 min);
  2. else longest-waiting Premium;
  3. else longest-waiting Standard.
"""
import json
import math
import os

import numpy as np
from scipy import stats

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

N_SERVERS = 3


def _poisson_arrivals(rate, T, rng):
    n = rng.poisson(rate * T)
    return np.sort(rng.uniform(0.0, T, size=n)).tolist()


def _residual_service(elapsed, mu, sigma, rng):
    """Remaining service of a lognormal call that has already lasted `elapsed`."""
    if elapsed <= 0:
        return float(rng.lognormal(mu, sigma))
    z0 = (math.log(elapsed) - mu) / sigma
    lo = stats.norm.cdf(z0)
    u = lo + (1.0 - lo) * rng.uniform()
    if u >= 1.0 - 1e-15:
        # extreme tail: fall back to a tiny extra amount
        total = elapsed * (1.0 + 1e-6)
    else:
        total = math.exp(mu + sigma * stats.norm.ppf(u))
    return max(total - elapsed, 0.0)


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    T = float(params.get("period_len", 30.0))
    mu = float(params["service_mu"])
    sigma = float(params["service_sigma"])
    thr = float(params.get("standard_wait_threshold", 5.0))
    fixed = fixed or {}

    # ---- arrivals ----
    arrP = fixed.get("arrivals_premium")
    if arrP is None:
        arrP = _poisson_arrivals(params["rate_premium"][period], T, rng)
    arrS = fixed.get("arrivals_standard")
    if arrS is None:
        arrS = _poisson_arrivals(params["rate_standard"][period], T, rng)
    arrivals = sorted([(float(a), "P") for a in arrP] + [(float(a), "S") for a in arrS])

    svc_fixed = list(fixed.get("service") or [])
    svc_idx = [0]

    def next_service():
        i = svc_idx[0]
        svc_idx[0] += 1
        if fixed.get("service") is not None and i < len(svc_fixed):
            return float(svc_fixed[i])
        return float(rng.lognormal(mu, sigma))

    # ---- initial state ----
    qP = []  # arrival times, FIFO
    qS = []
    for c in state.get("queue", []) or []:
        (qP if c["cls"] == "P" else qS).append(float(c["arr"]))
    qP.sort()
    qS.sort()

    free_at = [None] * N_SERVERS  # departure time, None if idle
    servers = state.get("servers", [None] * N_SERVERS) or [None] * N_SERVERS
    for k in range(N_SERVERS):
        s = servers[k] if k < len(servers) else None
        if s is None:
            continue
        el = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is not None:
            rem = max(float(tot) - el, 0.0)
        else:
            rem = _residual_service(el, mu, sigma, rng)
        free_at[k] = rem

    waits = {"P": [], "S": []}

    def pick(t):
        if qS and t - qS[0] >= thr - 1e-12:
            return "S"
        if qP:
            return "P"
        if qS:
            return "S"
        return None

    def start(k, t, cls):
        a = (qP if cls == "P" else qS).pop(0)
        waits[cls].append(t - a)
        free_at[k] = t + next_service()

    # Any idle server with a non-empty initial queue starts immediately.
    for k in range(N_SERVERS):
        if free_at[k] is None:
            c = pick(0.0)
            if c is None:
                break
            start(k, 0.0, c)

    ai = 0
    INF = float("inf")
    while True:
        # next departure (ties -> lowest-numbered agent)
        tdep, kdep = INF, -1
        for k in range(N_SERVERS):
            if free_at[k] is not None and free_at[k] < tdep:
                tdep, kdep = free_at[k], k
        tarr = arrivals[ai][0] if ai < len(arrivals) else INF
        t = min(tdep, tarr)
        if t >= T or t == INF:
            break
        if tdep <= tarr:
            free_at[kdep] = None
            c = pick(tdep)
            if c is not None:
                # lowest-numbered free agent takes it
                k = min(i for i in range(N_SERVERS) if free_at[i] is None)
                start(k, tdep, c)
        else:
            a, cls = arrivals[ai]
            ai += 1
            (qP if cls == "P" else qS).append(a)
            idle = [i for i in range(N_SERVERS) if free_at[i] is None]
            if idle:
                c = pick(a)
                start(idle[0], a, c)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
