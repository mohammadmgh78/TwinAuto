"""Discrete-event simulator of the call center, one 30-minute period at a time.

Model (estimated from data/history.jsonl, see fit.py):
- 3 agents, single queue, two classes (P = Premium, S = Standard).
- Agent 2 (index 1) takes no new calls during the lunch periods (default 5 and 6);
  a call in progress is completed.
- Free agents are assigned lowest-numbered first. Dispatch rule:
    1. longest-waiting S if it has waited >= cutoff
    2. else longest-waiting P
    3. else longest-waiting S
  The cutoff varies from day to day (drawn from its fitted distribution per call).
- Arrivals: Poisson, piecewise-constant rate per class and period.
- Service: lognormal; log-mean depends on whether the customer waited at least
  `svc_tau` minutes (customers who waited long have longer calls).
- Abandonment: waiting customers hang up after an exponential patience
  (class-specific rate). Abandoned customers leave for good.
"""
import json
import math
import os
import heapq

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None

PERIOD_LEN = 30.0
EPS = 1e-9


def _svc_mu(params, wait):
    s = params["service"]
    return s["mu_long"] if wait >= s["tau"] - 1e-12 else s["mu_short"]


def _sample_service(params, wait, rng):
    s = params["service"]
    return float(np.exp(rng.normal(_svc_mu(params, wait), s["sigma"])))


def _sample_remaining(params, wait, elapsed, rng):
    """Remaining service time given the elapsed service time (lognormal conditioned on > elapsed)."""
    s = params["service"]
    mu, sig = _svc_mu(params, wait), s["sigma"]
    if elapsed <= 0:
        return float(np.exp(rng.normal(mu, sig)))
    from scipy.stats import norm
    z0 = (math.log(elapsed) - mu) / sig
    p0 = norm.cdf(z0)
    if p0 > 1 - 1e-12:
        # far in the tail: approximate by a small exponential overshoot
        return float(rng.exponential(sig * elapsed / max(z0, 1.0)))
    u = p0 + (1 - p0) * rng.random()
    u = min(max(u, 1e-15), 1 - 1e-15)
    total = math.exp(mu + sig * norm.ppf(u))
    return max(total - elapsed, 1e-9)


def _sample_cutoff(params, rng):
    c = params["cutoff"]
    if "uniform" in c:
        lo, hi = c["uniform"]
        return float(lo if hi <= lo else rng.uniform(lo, hi))
    vals = c.get("values")
    if vals:
        w = c.get("weights")
        if w is None:
            return float(vals[rng.integers(len(vals))])
        return float(vals[rng.choice(len(vals), p=np.asarray(w) / np.sum(w))])
    return float(c.get("fixed", 3.0))


def _sample_patience(params, cls, rng, waited=0.0):
    """Residual patience: mixture of exponentials [(weight, rate), ...]; rate 0 = never abandons.
    For a customer who has already waited `waited` minutes, component weights are
    updated by the survival probability (memoryless within each component)."""
    ab = params["abandon"]
    comps = ab.get("mix_" + cls)
    if comps is None:
        comps = [(1.0, ab.get("rate_" + cls, 0.0))]
    if len(comps) == 1:
        rate = comps[0][1]
    else:
        w = np.array([c[0] * math.exp(-c[1] * max(waited, 0.0)) for c in comps], float)
        if w.sum() <= 0:
            w = np.array([c[0] for c in comps], float)
        rate = comps[rng.choice(len(comps), p=w / w.sum())][1]
    if rate <= 0:
        return math.inf
    return float(rng.exponential(1.0 / rate))


def simulate_period(state, period, fixed, rng, params=None):
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    out = _simulate(state, period, fixed, rng, params)
    return {"y": out["y"]}


def _simulate(state, period, fixed, rng, params=None, cutoff=None):
    if params is None:
        params = _DEFAULT_PARAMS
    if fixed is None:
        fixed = {}
    period = int(period)
    n_srv = len(state["servers"])
    lunch_agent = params["lunch"]["agent"]
    lunch_periods = set(params["lunch"]["periods"])
    off = (lambda k: k == lunch_agent and period in lunch_periods)
    if cutoff is None:
        cutoff = _sample_cutoff(params, rng)
    s_lifo = params.get("S_order", "fifo") == "lifo"
    k_slope = float(params["cutoff"].get("slope", 0.0))
    q_slope = float(params["cutoff"].get("qslope", 0.0))

    # ---- arrivals
    arrivals = []
    for cls, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
        given = fixed.get(key)
        if given is not None:
            ts = [float(a) for a in given]
        else:
            lam = params["arrival_rate"][cls][period] * PERIOD_LEN
            n = rng.poisson(lam)
            ts = list(np.sort(rng.uniform(0, PERIOD_LEN, n)))
        arrivals += [(t, cls) for t in ts]
    arrivals.sort()

    svc_list = list(fixed.get("service") or [])
    svc_idx = 0

    # ---- customers: id -> dict
    cust = {}
    queue = []  # ids in arrival order
    events = []  # (time, seq, type, payload)
    seq = 0

    def push(t, typ, payload):
        nonlocal seq
        heapq.heappush(events, (t, seq, typ, payload))
        seq += 1

    cid = 0
    for c in state["queue"]:
        cust[cid] = {"arr": float(c["arr"]), "cls": c["cls"], "alive": True}
        queue.append(cid)
        pat = _sample_patience(params, c["cls"], rng, waited=-float(c["arr"]))
        if pat < math.inf:
            push(pat, "aband", cid)
        cid += 1
    queue.sort(key=lambda i: cust[i]["arr"])

    busy_until = [0.0] * n_srv
    busy = [False] * n_srv
    for k, s in enumerate(state["servers"]):
        if s is None:
            continue
        busy[k] = True
        elapsed = float(s["elapsed"])
        if s.get("total") is not None:
            rem = max(float(s["total"]) - elapsed, 0.0)
        else:
            wait = -elapsed - float(s["arr"])
            rem = _sample_remaining(params, wait, elapsed, rng)
        busy_until[k] = rem
        push(rem, "dep", k)

    for (t, cls) in arrivals:
        push(t, "arr", (t, cls))

    waits = {"P": [], "S": []}
    lost = {"P": 0, "S": 0}

    def dispatch(t):
        nonlocal svc_idx
        while queue:
            free = [k for k in range(n_srv) if not busy[k] and not off(k)]
            if not free:
                return
            k = free[0]
            S = [i for i in queue if cust[i]["cls"] == "S"]
            P = [i for i in queue if cust[i]["cls"] == "P"]
            thr = cutoff + (k_slope * (t - cust[P[0]]["arr"]) if (P and k_slope) else 0.0)                 + q_slope * len(queue)
            if S and t - cust[S[0]]["arr"] >= thr - 1e-12:
                i = S[0]
            elif P:
                i = P[0]
            else:
                i = S[-1] if s_lifo else S[0]
            queue.remove(i)
            cust[i]["alive"] = False
            w = t - cust[i]["arr"]
            waits[cust[i]["cls"]].append(w)
            if svc_idx < len(svc_list):
                d = float(svc_list[svc_idx])
            else:
                d = _sample_service(params, w, rng)
            svc_idx += 1
            busy[k] = True
            busy_until[k] = t + d
            push(t + d, "dep", k)

    t = 0.0
    dispatch(t)
    while events:
        t, _, typ, payload = heapq.heappop(events)
        if t >= PERIOD_LEN:
            break
        if typ == "dep":
            k = payload
            if busy[k] and abs(busy_until[k] - t) < 1e-9:
                busy[k] = False
        elif typ == "arr":
            ta, cls = payload
            balk = params.get("balk", {}).get(cls)
            if balk:
                n_free = sum(1 for k in range(n_srv) if not busy[k] and not off(k))
                if n_free == 0:
                    pb = balk[min(len(queue), len(balk) - 1)]
                    if pb > 0 and rng.random() < pb:
                        lost[cls] += 1
                        continue
            cust[cid] = {"arr": ta, "cls": cls, "alive": True}
            queue.append(cid)
            pat = _sample_patience(params, cls, rng)
            if pat < math.inf and ta + pat < PERIOD_LEN:
                push(ta + pat, "aband", cid)
            cid += 1
        elif typ == "aband":
            i = payload
            if cust[i]["alive"] and i in queue:
                queue.remove(i)
                cust[i]["alive"] = False
                lost[cust[i]["cls"]] += 1
        # process all events at the same instant before dispatching
        if events and events[0][0] <= t + 1e-12:
            continue
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    endq = [cust[i]["cls"] for i in queue]
    return {"y": (y1, y2), "n_start": len(waits["P"]) + len(waits["S"]),
            "lost": lost, "endq": endq, "waits": waits}
