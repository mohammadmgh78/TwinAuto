"""Discrete-event simulator of the 3-agent, 2-class priority call center.

Model (as estimated from data/, see fit.py):
  * Poisson arrivals per class, piecewise-constant rate per 30-min period.
  * Service durations i.i.d. lognormal (mean ~3 min, CV ~0.5), same for both
    classes and all agents.  (The data contradict the "exponential" claim.)
  * Non-preemptive; strict priority Premium over Standard; FCFS within class;
    lowest-numbered free agent takes the call.
"""
import json
import math
import os

import numpy as np
from scipy import special

PERIOD_LEN = 30.0
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None
try:
    with open(os.path.join(_HERE, "params.json")) as f:
        _DEFAULT_PARAMS = json.load(f)
except OSError:
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- service
def _svc_new(rng, sp):
    if sp["dist"] == "lognormal":
        return float(rng.lognormal(sp["mu"], sp["sigma"]))
    return float(rng.exponential(sp["mean"]))


def _svc_remaining(rng, sp, elapsed):
    """Sample remaining service time given `elapsed` already received."""
    elapsed = max(float(elapsed), 0.0)
    if sp["dist"] != "lognormal":
        return float(rng.exponential(sp["mean"]))
    if elapsed <= 0:
        return _svc_new(rng, sp)
    mu, sig = sp["mu"], sp["sigma"]
    z0 = (math.log(elapsed) - mu) / sig
    # sample Z | Z > z0 by inverse CDF on the survival scale (stable in tails)
    s0 = special.ndtr(-z0)  # P(Z > z0)
    u = rng.random()
    if s0 > 1e-300:
        z = -special.ndtri(u * s0)
    else:
        z = z0 + rng.exponential(1.0 / max(z0, 1e-9))  # far tail approx
    z = max(z, z0)
    return max(math.exp(mu + sig * z) - elapsed, 0.0)


def _draw_tau(rng, prom):
    if not prom:
        return math.inf  # strict priority
    if prom.get("dist") == "normal":
        return max(float(rng.normal(prom["mean"], prom["sd"])), 0.0)
    return float(rng.uniform(prom["a"], prom["b"]))


def _poisson_times(rng, rate, length=PERIOD_LEN):
    n = rng.poisson(rate * length)
    return sorted(rng.uniform(0.0, length, n).tolist())


# ---------------------------------------------------------------- main
def simulate_period(state, period, fixed, rng, params=None):
    if params is None:
        params = _DEFAULT_PARAMS
    sp = params["service"]
    prom = params.get("promotion")
    fixed = fixed or {}

    # arrivals
    arr = {}
    for cls, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
        f = fixed.get(key)
        if f is not None:
            arr[cls] = sorted(float(t) for t in f)
        else:
            rate = params["arrival_rate"][cls][int(period)]
            arr[cls] = _poisson_times(rng, rate)
    svc_fixed = list(fixed.get("service") or [])
    svc_idx = 0

    def next_service():
        nonlocal svc_idx
        if svc_idx < len(svc_fixed):
            d = float(svc_fixed[svc_idx])
        else:
            d = _svc_new(rng, sp)
        svc_idx += 1
        return d

    # queues (arrival times), FCFS within class
    qP, qS = [], []  # qS entries: (arrival time, promotion deadline)
    for c in state.get("queue", []):
        a = float(c["arr"])
        if c["cls"] == "P":
            qP.append(a)
        else:
            qS.append((a, a + _draw_tau(rng, prom)))
    # server completion times relative to period start
    servers = state.get("servers", [None, None, None])
    n_srv = len(servers)
    free_at = [None] * n_srv
    for i, s in enumerate(servers):
        if s is None:
            continue
        el = float(s.get("elapsed", 0.0))
        if s.get("total") is not None:
            rem = max(float(s["total"]) - el, 0.0)
        else:
            rem = _svc_remaining(rng, sp, el)
        free_at[i] = rem

    waits = {"P": [], "S": []}
    events = [(t, "P") for t in arr["P"]] + [(t, "S") for t in arr["S"]]
    events.sort()
    ei = 0
    now = 0.0

    def dispatch(t):
        # assign waiting customers to idle servers (lowest index first)
        for i in range(n_srv):
            if free_at[i] is not None and free_at[i] <= t:
                free_at[i] = None
        for i in range(n_srv):
            if free_at[i] is None:
                take_S = bool(qS) and (not qP or any(dl <= t for _, dl in qS))
                if take_S:
                    a, _ = qS.pop(0); waits["S"].append(t - a)
                elif qP:
                    a = qP.pop(0); waits["P"].append(t - a)
                else:
                    break
                free_at[i] = t + next_service()

    dispatch(0.0)
    while True:
        t_arr = events[ei][0] if ei < len(events) else math.inf
        busy = [x for x in free_at if x is not None]
        t_dep = min(busy) if busy else math.inf
        t = min(t_arr, t_dep)
        if t >= PERIOD_LEN:
            break
        if t_dep <= t_arr:
            # departure(s) first at ties
            for i in range(n_srv):
                if free_at[i] is not None and free_at[i] <= t:
                    free_at[i] = None
            dispatch(t)
        else:
            _, cls = events[ei]; ei += 1
            if cls == "P":
                qP.append(t)
            else:
                qS.append((t, t + _draw_tau(rng, prom)))
            dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
