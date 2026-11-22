"""Discrete-event simulator of one 30-minute period of the call center.

3 identical agents, one queue, non-preemptive service. Dispatch rule when an
agent is free: if a Premium customer is waiting, serve the first Premium unless
some waiting Standard customer has exceeded its personal waiting tolerance tau
(tau ~ Normal(mu, sd), drawn per Standard customer), in which case serve the
first Standard. FIFO within each class. Lowest-numbered free agent is used.
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except Exception:  # pragma: no cover
    _DEFAULT_PARAMS = None

PERIOD_LEN = 30.0


def _sample_service(rng, sp):
    return float(math.exp(sp["mu"] + sp["sigma"] * rng.standard_normal()))


def _sample_remaining(rng, sp, elapsed):
    """Remaining service given `elapsed` already received (lognormal conditional)."""
    if elapsed <= 0:
        return _sample_service(rng, sp)
    z0 = (math.log(elapsed) - sp["mu"]) / sp["sigma"]
    s0 = float(ndtr(-z0))
    u = rng.random()
    if s0 < 1e-300:
        return 1e-6
    # inverse survival: S(z) = s0 * (1-u)
    z = -float(ndtri(s0 * (1.0 - u))) if u < 1 else z0
    total = math.exp(sp["mu"] + sp["sigma"] * z)
    return max(total - elapsed, 1e-9)


def _sample_tau(rng, tp, lower=None):
    mu, sd = tp["mu"], tp["sd"]
    if lower is None:
        return float(mu + sd * rng.standard_normal())
    u = rng.random()
    s0 = float(ndtr(-(lower - mu) / sd))
    if s0 < 1e-300:
        return float(lower + 1e-6)
    q = s0 * (1.0 - u)
    if q <= 0:
        return float(lower + 1e-6)
    return float(mu - sd * float(ndtri(q)))


def _poisson_times(rng, rate, T):
    n = rng.poisson(rate * T)
    return np.sort(rng.random(n) * T).tolist()


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    T = float(params.get("period_len", PERIOD_LEN))
    sp = params["service"]
    tp = params["tolerance"]
    rates = params["arrival_rates"]
    fixed = fixed or {}

    # ---- arrivals
    ap = fixed.get("arrivals_premium")
    ast = fixed.get("arrivals_standard")
    if ap is None:
        ap = _poisson_times(rng, rates["P"][period], T)
    if ast is None:
        ast = _poisson_times(rng, rates["S"][period], T)
    arrivals = [(float(a), "P") for a in ap] + [(float(a), "S") for a in ast]
    arrivals.sort(key=lambda x: x[0])

    svc_fixed = list(fixed.get("service") or [])
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_fixed):
            s = float(svc_fixed[svc_idx[0]])
            svc_idx[0] += 1
            return s
        return _sample_service(rng, sp)

    # ---- initial servers
    servers = state.get("servers", [None, None, None])
    n_srv = len(servers)
    free_at = [0.0] * n_srv  # time at which server becomes free (<=0 => idle)
    busy = [False] * n_srv
    srv_starts = []  # (start_time, cls) of customers currently in service
    for i, s in enumerate(servers):
        if s is None:
            continue
        busy[i] = True
        e = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is not None:
            rem = float(tot) - e
            if rem < 0:
                rem = 0.0
        else:
            rem = _sample_remaining(rng, sp, e)
        free_at[i] = rem
        srv_starts.append((-e, s.get("cls")))

    # ---- initial queue (with tolerance for Standard customers)
    queue = []  # dicts: arr, cls, tau
    for c in state.get("queue", []):
        a = float(c["arr"])
        cls = c["cls"]
        tau = None
        if cls == "S":
            # passed over (at least) whenever a Premium started service after this arrival
            lower = None
            for st, scl in srv_starts:
                if scl == "P" and st > a:
                    lw = st - a
                    lower = lw if lower is None else max(lower, lw)
            # A Standard customer still waiting at the period start is treated
            # as not yet overdue: tau is drawn conditional on exceeding its
            # current wait (and any wait at which it was visibly passed over).
            lower = max(lower or 0.0, -a)
            tau = _sample_tau(rng, tp, lower)
        queue.append({"arr": a, "cls": cls, "tau": tau})

    waits = {"P": [], "S": []}

    def dispatch(t):
        while queue:
            idle = [i for i in range(n_srv) if not busy[i]]
            if not idle:
                return
            i = idle[0]
            hasP = any(c["cls"] == "P" for c in queue)
            pick = None
            if hasP:
                overdue = any(c["cls"] == "S" and (t - c["arr"]) >= c["tau"] for c in queue)
                want = "S" if overdue else "P"
            else:
                want = "S"
            for k, c in enumerate(queue):
                if c["cls"] == want:
                    pick = k
                    break
            c = queue.pop(pick)
            if t < T:
                waits[c["cls"]].append(t - c["arr"])
            busy[i] = True
            free_at[i] = t + next_service()

    # customers in queue at t=0 with idle servers start immediately
    dispatch(0.0)

    ai = 0
    while True:
        # next departure
        nd = None
        for i in range(n_srv):
            if busy[i] and (nd is None or free_at[i] < free_at[nd]):
                nd = i
        td = free_at[nd] if nd is not None else math.inf
        ta = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t = min(td, ta)
        if t >= T:
            break
        if td <= ta:
            busy[nd] = False
            dispatch(td)
        else:
            a, cls = arrivals[ai]
            ai += 1
            tau = _sample_tau(rng, tp) if cls == "S" else None
            queue.append({"arr": a, "cls": cls, "tau": tau})
            dispatch(a)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
