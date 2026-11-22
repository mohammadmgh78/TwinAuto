"""Discrete-event simulator of one 30-minute period of the call center.

Model (inferred from the historical data, see sim/README.md):
  * 3 agents, single queue, two classes (P = Premium, S = Standard).
  * Poisson arrivals, piecewise-constant rate per half-hour period and class.
  * Dispatch (lowest-numbered free agent first):
      1. longest-waiting Standard customer if it has waited >= cutoff,
      2. else longest-waiting Premium customer,
      3. else longest-waiting Standard customer.
    "Waited" is measured from the customer's original arrival time.
  * Impatience with callbacks: a queued customer hangs up after an exponential
    patience time.  With probability `retry_p` they call back after an
    exponential delay, keeping their original arrival time (and hence their
    place / waiting time); otherwise they are lost.  Customers who are
    "away" (between hang-up and callback) are still listed in state['queue'].
  * Agent 2 (index 1) takes a lunch break: it starts no service in
    [break_start, break_end) (absolute minutes from start of day).
  * Service times: lognormal; customers who waited >= svc_thr minutes have a
    longer-call distribution (mu1, sig1) than the others (mu0, sig0).
"""
import json
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS = None


def _load_default():
    global _PARAMS
    if _PARAMS is None:
        with open(os.path.join(_HERE, "params.json")) as f:
            _PARAMS = json.load(f)
    return _PARAMS


try:
    _load_default()
except Exception:  # params.json may not exist yet while fitting
    _PARAMS = None

INF = float("inf")
PERIOD_LEN = 30.0


def _cls_param(params, key, cls):
    v = params[key]
    if isinstance(v, dict):
        return v[cls]
    return v


def _sample_service(params, wait, rng):
    if wait >= params["svc_thr"] - 1e-12:
        mu, sig = params["mu1"], params["sig1"]
    else:
        mu, sig = params["mu0"], params["sig0"]
    return float(math.exp(mu + sig * rng.standard_normal()))


def _sample_service_residual(params, wait, elapsed, rng):
    """Remaining service time given `elapsed` already received (rejection)."""
    if wait >= params["svc_thr"] - 1e-12:
        mu, sig = params["mu1"], params["sig1"]
    else:
        mu, sig = params["mu0"], params["sig0"]
    # inverse-cdf sampling from the lognormal truncated to (elapsed, inf)
    from math import erf, sqrt, log, exp
    if elapsed <= 0:
        return float(exp(mu + sig * rng.standard_normal()))
    z0 = (log(elapsed) - mu) / sig
    p0 = 0.5 * (1.0 + erf(z0 / sqrt(2.0)))
    u = p0 + (1.0 - p0) * rng.random()
    u = min(max(u, 1e-15), 1 - 1e-15)
    z = _norm_ppf(u)
    s = exp(mu + sig * z)
    return float(max(s - elapsed, 1e-9))


def _norm_ppf(p):
    # Acklam's rational approximation (sufficient accuracy for simulation)
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549671010114999e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow = 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
               ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > 1 - plow:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / \
                ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5
    r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / \
           (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def _poisson_times(rate, rng):
    if rate <= 0:
        return []
    n = rng.poisson(rate * PERIOD_LEN)
    return sorted(rng.uniform(0.0, PERIOD_LEN, size=n).tolist())


def _gamma_draw(mean, shape, rng):
    if mean >= INF or mean > 1e8:
        return INF
    if shape == 1.0:
        return float(rng.exponential(mean))
    return float(rng.gamma(shape, mean / shape))


def _patience(params, cls, rng):
    return _gamma_draw(_cls_param(params, "patience", cls), params.get("patience_shape", 1.0), rng)


def _retry_delay(params, rng):
    return _gamma_draw(params["retry_delay"], params.get("retry_shape", 1.0), rng)


def _init_waiting(c, params, rng):
    """Sample whether a customer listed in the queue at time 0 is present in
    the queue or away (between hang-up and callback), by simulating its
    abandon/callback history from its arrival up to time 0."""
    cls = c["cls"]
    t = c["arr"]
    while True:
        tau = _patience(params, cls, rng)
        if t + tau >= 0.0:
            return ("Q", t + tau)      # in queue, abandons at t+tau
        t = t + tau                    # hung up at t; must have called back
        d = _retry_delay(params, rng)
        if t + d >= 0.0:
            return ("O", t + d)        # away, returns at t+d
        t = t + d


def simulate_period(state, period, fixed, rng, params=None, return_details=False):
    if params is None:
        params = _load_default()
    fixed = fixed or {}
    t0 = period * PERIOD_LEN
    cutoff = params["cutoff"]
    rule = params.get("rule", "F1")
    retry_p = params["retry_p"]
    mret = params["retry_delay"]
    b_agent = params.get("break_agent", 1)
    b0 = params.get("break_start", INF) - t0
    b1 = params.get("break_end", INF) - t0

    # ---- arrivals -------------------------------------------------------
    arr_lists = {}
    for cls, key, lk in (("P", "arrivals_premium", "lam_P"), ("S", "arrivals_standard", "lam_S")):
        a = fixed.get(key)
        if a is None:
            a = _poisson_times(params[lk][period], rng)
        arr_lists[cls] = list(a)
    arrivals = sorted([(a, "P") for a in arr_lists["P"]] + [(a, "S") for a in arr_lists["S"]])
    svc_fixed = fixed.get("service")
    svc_fixed = list(svc_fixed) if svc_fixed is not None else []
    k_svc = 0

    # ---- customers in system ------------------------------------------
    # each waiting customer: [arr, cls, status, t_event]
    waiting = []
    for c in state.get("queue", []):
        st, te = _init_waiting(c, params, rng)
        waiting.append([float(c["arr"]), c["cls"], st, te])

    ends = [None, None, None]
    cur = [None, None, None]
    for j, s in enumerate(state.get("servers", [None, None, None])):
        if s is None:
            continue
        if s.get("total") is not None:
            ends[j] = float(s["total"]) - float(s["elapsed"])
        else:
            w = -float(s["elapsed"]) - float(s["arr"])
            ends[j] = _sample_service_residual(params, w, float(s["elapsed"]), rng)
        if ends[j] < 0:
            ends[j] = 0.0
        cur[j] = {"arr": float(s["arr"]), "cls": s["cls"], "start": -float(s["elapsed"]), "total": ends[j] + float(s["elapsed"])}

    waits = {"P": [], "S": []}
    n_lost = 0
    ia = 0
    T = 0.0

    def available(j, T):
        return not (j == b_agent and b0 <= T < b1)

    def dispatch(T):
        nonlocal k_svc
        for j in range(3):
            if ends[j] is not None or not available(j, T):
                continue
            # pick per rule among queued customers (status Q), by arrival order
            oldS = None
            oldP = None
            for c in waiting:
                if c[2] != "Q":
                    continue
                if c[1] == "S":
                    if oldS is None or c[0] < oldS[0]:
                        oldS = c
                else:
                    if oldP is None or c[0] < oldP[0]:
                        oldP = c
            if oldS is None and oldP is None:
                return
            if oldS is not None and T - oldS[0] >= cutoff - 1e-12:
                if rule == "H" and oldP is not None and oldP[0] < oldS[0]:
                    c = oldP
                else:
                    c = oldS
            elif oldP is not None:
                c = oldP
            else:
                c = oldS
            waiting.remove(c)
            w = T - c[0]
            if k_svc < len(svc_fixed):
                s = float(svc_fixed[k_svc])
            else:
                s = _sample_service(params, w, rng)
            k_svc += 1
            ends[j] = T + s
            cur[j] = {"arr": c[0], "cls": c[1], "start": T, "total": s}
            waits[c[1]].append(w)

    dispatch(T)
    while True:
        na = arrivals[ia][0] if ia < len(arrivals) else INF
        nd = INF
        jd = -1
        for j in range(3):
            if ends[j] is not None and ends[j] < nd:
                nd = ends[j]
                jd = j
        nw = INF
        cw = None
        for c in waiting:
            if c[3] < nw:
                nw = c[3]
                cw = c
        nb = INF
        if b1 > T and b1 < PERIOD_LEN and b1 > 0:
            nb = b1
        t = min(na, nd, nw, nb)
        if t >= PERIOD_LEN:
            break
        T = max(T, t)
        if t == nd:
            ends[jd] = None
        elif t == na:
            a, cls = arrivals[ia]
            ia += 1
            waiting.append([a, cls, "Q", a + _patience(params, cls, rng)])
        elif t == nw:
            if cw[2] == "Q":
                # hang up
                if rng.random() < _cls_param(params, "retry_p", cw[1]):
                    cw[2] = "O"
                    cw[3] = T + _retry_delay(params, rng)
                else:
                    waiting.remove(cw)
                    n_lost += 1
            else:
                # callback: back in queue with fresh patience
                cw[2] = "Q"
                cw[3] = T + _patience(params, cw[1], rng)
        # (otherwise: the break ended; just re-dispatch)
        dispatch(T)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    out = {"y": (y1, y2)}
    if return_details:
        out["lost"] = n_lost
        out["n_start"] = k_svc
        out["n_queue_end"] = len(waiting)
        out["n_away_end"] = sum(1 for c in waiting if c[2] == "O")
        out["end_state"] = {
            "queue": [{"arr": c[0] - PERIOD_LEN, "cls": c[1]} for c in sorted(waiting, key=lambda c: c[0])],
            "servers": [None if ends[j] is None else {"arr": cur[j]["arr"] - PERIOD_LEN, "cls": cur[j]["cls"],
                        "elapsed": PERIOD_LEN - cur[j]["start"], "total": cur[j]["total"]} for j in range(3)]}
        out["idle_with_queue"] = sum(1 for j in range(3) if ends[j] is None) > 0 and len(waiting) > 0
    return out
