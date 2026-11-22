"""Discrete-event simulator of the two-class, three-agent call center (one 30-minute period)."""
import json
import math
import os

import numpy as np
from scipy import stats

PERIOD_LEN = 30.0
N_SERVERS = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except OSError:  # pragma: no cover
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- input models
def _sample_arrivals(rate, rng):
    """Homogeneous Poisson process on [0, PERIOD_LEN)."""
    n = rng.poisson(rate * PERIOD_LEN)
    return np.sort(rng.uniform(0.0, PERIOD_LEN, size=n)).tolist()


def _sample_service(params, rng):
    return float(math.exp(params["service_mu"] + params["service_sigma"] * rng.standard_normal()))


def _sample_remaining(elapsed, params, rng):
    """Remaining lognormal service time given that `elapsed` has already been received."""
    mu, sig = params["service_mu"], params["service_sigma"]
    if elapsed <= 0:
        return _sample_service(params, rng)
    z0 = (math.log(elapsed) - mu) / sig
    tail = stats.norm.sf(z0)  # P(S > elapsed)
    if tail <= 1e-300:
        return 1e-9
    v = rng.uniform(0.0, tail)
    z = stats.norm.isf(v)
    total = math.exp(mu + sig * z)
    return max(total - elapsed, 1e-12)


def _theta_bounds(state):
    """Bounds on the day's cutoff implied by the observed state.

    A Standard customer started at t0 while some Premium was waiting  => theta <= its wait.
    A Premium customer started at t0 while some Standard had waited w => theta > w.
    """
    lo, hi = -math.inf, math.inf
    queue = state.get("queue") or []
    servers = state.get("servers") or []
    # everyone known: (arr, cls, start or None)
    people = [(float(c["arr"]), c["cls"], None) for c in queue]
    busy = []
    for s in servers:
        if s is not None:
            t0 = -float(s["elapsed"])
            people.append((float(s["arr"]), s["cls"], t0))
            busy.append((float(s["arr"]), s["cls"], t0))
    for arr, cls, t0 in busy:
        # customers of the other class waiting at t0: arrived before t0 and not started by t0
        waiting = [(a, c) for (a, c, st) in people
                   if a < t0 and (st is None or st > t0)]
        if cls == "S":
            if any(c == "P" for a, c in waiting):
                hi = min(hi, t0 - arr)
        else:
            ws = [t0 - a for a, c in waiting if c == "S"]
            if ws:
                lo = max(lo, max(ws))
    return lo, hi


def _sample_theta(state, params, rng):
    a, b = float(params["theta_lo"]), float(params["theta_hi"])
    lo, hi = _theta_bounds(state)
    a2, b2 = max(a, lo), min(b, hi)
    if a2 < b2:
        return float(rng.uniform(a2, b2))
    # inconsistent with prior support: use the nearest feasible value
    if lo <= hi and math.isfinite(lo) and math.isfinite(hi):
        return float(rng.uniform(lo, hi)) if lo < hi else float(lo)
    return float(min(max(rng.uniform(a, b), lo), hi))


# ---------------------------------------------------------------- simulation
def simulate_period(state, period, fixed, rng, params=None) -> dict:
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    period = int(period)

    theta = _sample_theta(state, params, rng)

    arr_p = fixed.get("arrivals_premium")
    if arr_p is None:
        arr_p = _sample_arrivals(params["rate_premium"][period], rng)
    arr_s = fixed.get("arrivals_standard")
    if arr_s is None:
        arr_s = _sample_arrivals(params["rate_standard"][period], rng)
    svc_fixed = fixed.get("service")
    svc_fixed = list(svc_fixed) if svc_fixed is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_fixed):
            v = float(svc_fixed[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _sample_service(params, rng)

    arrivals = sorted([(float(a), "P") for a in arr_p] + [(float(a), "S") for a in arr_s])

    q_p, q_s = [], []  # FIFO lists of arrival times
    for c in state.get("queue") or []:
        (q_p if c["cls"] == "P" else q_s).append(float(c["arr"]))
    q_p.sort()
    q_s.sort()

    free_at = [None] * N_SERVERS  # completion time, None if idle
    for i, s in enumerate((state.get("servers") or [None] * N_SERVERS)[:N_SERVERS]):
        if s is None:
            continue
        e = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is not None:
            rem = max(float(tot) - e, 0.0)
        else:
            rem = _sample_remaining(e, params, rng)
        free_at[i] = rem

    waits = {"P": [], "S": []}

    def pick(t):
        if q_s and t - q_s[0] >= theta:
            return "S", q_s.pop(0)
        if q_p:
            return "P", q_p.pop(0)
        if q_s:
            return "S", q_s.pop(0)
        return None, None

    def start(i, t, cls, a):
        waits[cls].append(t - a)
        free_at[i] = t + next_service()

    # idle servers at time 0 take waiting customers
    for i in range(N_SERVERS):
        if free_at[i] is None:
            cls, a = pick(0.0)
            if cls is not None:
                start(i, 0.0, cls, a)

    ai = 0
    while True:
        # next completion (lowest index on ties)
        tc, ic = math.inf, -1
        for i in range(N_SERVERS):
            if free_at[i] is not None and free_at[i] < tc:
                tc, ic = free_at[i], i
        ta = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t = min(tc, ta)
        if t >= PERIOD_LEN:
            break
        if tc <= ta:
            free_at[ic] = None
            cls, a = pick(tc)
            if cls is not None:
                start(ic, tc, cls, a)
        else:
            a, cls = arrivals[ai]
            ai += 1
            (q_p if cls == "P" else q_s).append(a)
            for i in range(N_SERVERS):
                if free_at[i] is None:
                    c2, a2 = pick(a)
                    if c2 is not None:
                        start(i, a, c2, a2)
                    break

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
