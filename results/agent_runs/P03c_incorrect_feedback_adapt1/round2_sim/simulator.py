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
except Exception:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _gen_arrivals(rate, rng):
    if rate <= 0:
        return []
    n = rng.poisson(rate * PERIOD_LEN)
    return sorted(rng.uniform(0.0, PERIOD_LEN, size=n).tolist())


def _sample_service(params, rng):
    return float(rng.lognormal(params["service_mu"], params["service_sigma"]))


def _sample_remaining(elapsed, params, rng):
    mu, sg = params["service_mu"], params["service_sigma"]
    if elapsed <= 0:
        return _sample_service(params, rng)
    z0 = (math.log(elapsed) - mu) / sg
    f0 = float(ndtr(z0))
    if f0 >= 1.0 - 1e-12:
        return 1e-6
    u = f0 + (1.0 - f0) * rng.random()
    u = min(max(u, 1e-15), 1 - 1e-15)
    total = math.exp(mu + sg * float(ndtri(u)))
    return max(total - elapsed, 1e-9)


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    # The cutoff varies by day (inferred from the event log); a period does not
    # know its day, so draw the day's cutoff from the fitted distribution.
    lo = params.get("cutoff_lo")
    hi = params.get("cutoff_hi")
    if lo is not None and hi is not None and hi > lo:
        cutoff = float(rng.uniform(lo, hi))
    else:
        cutoff = float(params.get("cutoff", 3.0))
    k = int(period)

    arr_p = fixed.get("arrivals_premium")
    arr_s = fixed.get("arrivals_standard")
    if arr_p is None:
        arr_p = _gen_arrivals(params["rate_premium"][k], rng)
    if arr_s is None:
        arr_s = _gen_arrivals(params["rate_standard"][k], rng)
    svc_fixed = list(fixed.get("service") or [])
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_fixed):
            v = float(svc_fixed[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _sample_service(params, rng)

    # Waiting lines per class, each in arrival order: list of arrival times
    q_p, q_s = [], []
    for c in state.get("queue", []) or []:
        (q_p if c["cls"] == "P" else q_s).append(float(c["arr"]))
    q_p.sort()
    q_s.sort()

    servers = state.get("servers", [None, None, None]) or [None, None, None]
    n_srv = len(servers)
    free_at = [0.0] * n_srv  # time server becomes free (0 if idle)
    for i, s in enumerate(servers):
        if s is None:
            continue
        el = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is not None:
            rem = max(float(tot) - el, 0.0)
        else:
            rem = _sample_remaining(el, params, rng)
        free_at[i] = rem

    waits = {"P": [], "S": []}

    # Merge arrivals into event list
    arrivals = [(float(t), "P") for t in arr_p] + [(float(t), "S") for t in arr_s]
    arrivals.sort()
    ai = 0
    n_arr = len(arrivals)

    def pick(t):
        if q_s and t - q_s[0] >= cutoff - 1e-12:
            return "S", q_s.pop(0)
        if q_p:
            return "P", q_p.pop(0)
        if q_s:
            return "S", q_s.pop(0)
        return None, None

    def dispatch(t):
        # assign waiting customers to free agents, lowest-numbered first
        while q_p or q_s:
            free = [i for i in range(n_srv) if free_at[i] <= t + 1e-12]
            if not free:
                return
            i = free[0]
            cls, a = pick(t)
            waits[cls].append(t - a)
            free_at[i] = t + next_service()

    t = 0.0
    dispatch(t)
    while True:
        # next departure time (among busy servers after t) and next arrival
        busy = [free_at[i] for i in range(n_srv) if free_at[i] > t + 1e-12]
        t_dep = min(busy) if busy else math.inf
        t_arr = arrivals[ai][0] if ai < n_arr else math.inf
        t_next = min(t_dep, t_arr)
        if t_next > PERIOD_LEN or t_next == math.inf:
            break
        if t_dep <= t_arr:
            t = t_dep
            dispatch(t)
        else:
            t = t_arr
            cls = arrivals[ai][1]
            ai += 1
            (q_p if cls == "P" else q_s).append(t)
            dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
