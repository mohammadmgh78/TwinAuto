"""Discrete-event simulator of one 30-minute period of the call center.

Logic (estimated from the event log, see fit.py):
  * 3 agents, single queue, FCFS within each class, lowest-numbered free agent
    takes an arriving call.
  * When an agent frees up and only one class is waiting, the oldest customer
    of that class is taken. When both classes are waiting, the oldest Standard
    customer is taken iff
        wait_of_oldest_S + c * number_of_S_waiting > T,
    otherwise the oldest Premium customer. T is a day-level threshold that is
    unobserved in the state, so it is drawn once per simulated period from its
    fitted Normal distribution.
  * Service times lognormal; Poisson arrivals with per-period rates.
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

PERIOD_LEN = 30.0
_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except Exception:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _service_draw(rng, sp):
    return float(np.exp(sp["mu"] + sp["sigma"] * rng.standard_normal()))


def _remaining_service(rng, sp, elapsed):
    """Remaining service time given `elapsed` already received (lognormal)."""
    if elapsed <= 0:
        return _service_draw(rng, sp)
    z0 = (math.log(elapsed) - sp["mu"]) / sp["sigma"]
    lo = norm.cdf(z0)
    if lo > 1 - 1e-12:
        # far tail: approximate with a small exponential residual
        return float(rng.exponential(elapsed * sp["sigma"] ** 2 / max(z0, 1.0)))
    u = lo + (1 - lo) * rng.random()
    u = min(max(u, 1e-15), 1 - 1e-15)
    total = math.exp(sp["mu"] + sp["sigma"] * norm.ppf(u))
    return max(total - elapsed, 1e-9)


def _poisson_arrivals(rng, rate):
    if rate <= 0:
        return []
    n = rng.poisson(rate * PERIOD_LEN)
    return sorted((rng.random(n) * PERIOD_LEN).tolist())


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    sp = params["service"]
    rates = params["arrival_rates"]
    sel = params["selection"]
    c_n = float(sel["c"])
    T = float(sel["T_mu"]) + float(sel["T_sd"]) * rng.standard_normal()
    fixed = fixed or {}

    # ---- arrivals
    ap = fixed.get("arrivals_premium")
    as_ = fixed.get("arrivals_standard")
    ap = sorted(ap) if ap is not None else _poisson_arrivals(rng, rates["P"][period])
    as_ = sorted(as_) if as_ is not None else _poisson_arrivals(rng, rates["S"][period])
    arrivals = sorted([(t, "P") for t in ap] + [(t, "S") for t in as_])

    # ---- service durations for starts in this period
    fsvc = fixed.get("service")
    fsvc = list(fsvc) if fsvc is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(fsvc):
            s = float(fsvc[svc_idx[0]])
            svc_idx[0] += 1
            return s
        return _service_draw(rng, sp)

    # ---- initial state
    qP, qS = [], []  # arrival times, FCFS
    for c in state.get("queue", []):
        (qP if c["cls"] == "P" else qS).append(float(c["arr"]))
    servers = []  # end time or None
    for s in state.get("servers", [None, None, None]):
        if s is None:
            servers.append(None)
        else:
            if s.get("total") is not None:
                rem = max(float(s["total"]) - float(s.get("elapsed", 0.0)), 0.0)
            else:
                rem = _remaining_service(rng, sp, float(s.get("elapsed", 0.0)))
            servers.append(rem)

    waits = {"P": [], "S": []}

    def start(k, t, arr, cls):
        waits[cls].append(t - arr)
        servers[k] = t + next_service()

    def choose(t):
        """Return class to serve from the queue (assumes non-empty)."""
        if qP and qS:
            return "S" if (t - qS[0]) + c_n * len(qS) > T else "P"
        return "P" if qP else "S"

    # Servers that are idle at time 0 while customers wait (should not occur
    # in recorded states, but handle it): fill them, lowest index first.
    for k in range(len(servers)):
        if servers[k] is None and (qP or qS):
            c = choose(0.0)
            arr = (qP if c == "P" else qS).pop(0)
            start(k, 0.0, arr, c)

    ai = 0
    while True:
        # next departure
        kd, td = None, math.inf
        for k, e in enumerate(servers):
            if e is not None and e < td:
                kd, td = k, e
        ta = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t = min(td, ta)
        if t >= PERIOD_LEN:
            break
        if td <= ta:
            servers[kd] = None
            if qP or qS:
                c = choose(td)
                arr = (qP if c == "P" else qS).pop(0)
                start(kd, td, arr, c)
        else:
            _, cls = arrivals[ai]
            ai += 1
            free = [k for k, e in enumerate(servers) if e is None]
            if free and not qP and not qS:
                start(free[0], ta, ta, cls)
            else:
                (qP if cls == "P" else qS).append(ta)
                if free:  # defensive; queue non-empty with free server
                    c = choose(ta)
                    arr = (qP if c == "P" else qS).pop(0)
                    start(free[0], ta, arr, c)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
