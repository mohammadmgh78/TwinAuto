"""Discrete-event simulation of one 30-minute period of the call center.

3 agents, single queue, two classes (P = Premium, S = Standard), non-preemptive.
When an agent becomes free (lowest-numbered free agent first) it takes:
  1. the longest-waiting Standard customer if it has waited >= 5 min,
  2. else the longest-waiting Premium customer,
  3. else the longest-waiting Standard customer.
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
_EPS = 1e-9

try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except OSError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _poisson_arrivals(rate, T, rng):
    if rate <= 0:
        return []
    n = rng.poisson(rate * T)
    return sorted(rng.uniform(0.0, T, size=n).tolist())


def _sample_service(mu, sigma, rng):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _sample_remaining(elapsed, mu, sigma, rng):
    """Remaining service of a lognormal duration conditioned on exceeding elapsed."""
    if elapsed is None or elapsed <= 0:
        return _sample_service(mu, sigma, rng)
    z_e = (math.log(elapsed) - mu) / sigma
    sf_e = norm.sf(z_e)
    u = rng.uniform()
    if sf_e <= 0:
        # extremely far tail: fall back to elapsed + small exponential tail approx
        return float(elapsed * sigma ** 2 / max(z_e, 1.0) * rng.exponential())
    z = norm.isf(u * sf_e)
    total = math.exp(mu + sigma * z)
    return max(total - elapsed, 0.0)


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    T = float(params.get("period_length", 30.0))
    mu = float(params["service_lognorm_mu"])
    sigma = float(params["service_lognorm_sigma"])
    thr = float(params.get("standard_wait_threshold", 5.0))
    n_periods = len(params["rate_premium"])
    p_idx = min(max(int(period), 0), n_periods - 1)

    # ---- arrivals --------------------------------------------------------
    arrP = fixed.get("arrivals_premium")
    arrS = fixed.get("arrivals_standard")
    if arrP is None:
        arrP = _poisson_arrivals(params["rate_premium"][p_idx], T, rng)
    if arrS is None:
        arrS = _poisson_arrivals(params["rate_standard"][p_idx], T, rng)
    arrivals = [(float(a), "P") for a in arrP if a < T] + \
               [(float(a), "S") for a in arrS if a < T]
    arrivals.sort(key=lambda x: x[0])

    fixed_service = list(fixed.get("service") or [])
    svc_ptr = [0]

    def next_service():
        if svc_ptr[0] < len(fixed_service):
            v = float(fixed_service[svc_ptr[0]])
            svc_ptr[0] += 1
            return v
        return _sample_service(mu, sigma, rng)

    # ---- initial state ---------------------------------------------------
    queue = [{"arr": float(c["arr"]), "cls": c["cls"]} for c in (state.get("queue") or [])]
    servers_in = list(state.get("servers") or [])
    n_srv = max(int(params.get("n_servers", 3)), len(servers_in))
    servers_in += [None] * (n_srv - len(servers_in))
    busy_until = [None] * n_srv  # completion time relative to period start
    for i, s in enumerate(servers_in):
        if s is None:
            continue
        el = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is not None:
            rem = max(float(tot) - el, 0.0)
        else:
            rem = _sample_remaining(el, mu, sigma, rng)
        busy_until[i] = rem

    waits = {"P": [], "S": []}

    def pick(t):
        """Index in queue of the customer to serve next, or None."""
        if not queue:
            return None
        iS = next((k for k, c in enumerate(queue) if c["cls"] == "S"), None)
        if iS is not None and t - queue[iS]["arr"] >= thr - _EPS:
            return iS
        iP = next((k for k, c in enumerate(queue) if c["cls"] == "P"), None)
        if iP is not None:
            return iP
        return iS

    def dispatch(t):
        # assign free agents, lowest-numbered first
        for i in range(n_srv):
            if busy_until[i] is not None:
                continue
            k = pick(t)
            if k is None:
                return
            c = queue.pop(k)
            waits[c["cls"]].append(t - c["arr"])
            busy_until[i] = t + next_service()

    # ---- event loop ------------------------------------------------------
    t = 0.0
    dispatch(t)
    ai = 0
    while True:
        next_arr = arrivals[ai][0] if ai < len(arrivals) else math.inf
        pending = [b for b in busy_until if b is not None]
        next_dep = min(pending) if pending else math.inf
        t_next = min(next_arr, next_dep)
        if t_next >= T:
            break
        t = t_next
        if next_dep <= next_arr:
            # all departures at this instant
            for i in range(n_srv):
                if busy_until[i] is not None and busy_until[i] <= t:
                    busy_until[i] = None
        else:
            a, cls = arrivals[ai]
            ai += 1
            queue.append({"arr": a, "cls": cls})
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
