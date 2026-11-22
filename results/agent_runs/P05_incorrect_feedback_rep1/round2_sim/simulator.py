"""Discrete-event simulator of the call center, one 30-minute period at a time.

Model (inferred from the historical data, see fit.py):
  * 3 agents, single queue, two classes (P = Premium, S = Standard).
  * Agent-dependent lognormal service durations.
  * Agent 2 (index 1) is on a scheduled break during part of the day; it finishes
    the call in progress, then takes no new call until the break ends.
  * Customers abandon the queue when their patience (class-specific, fitted
    distribution) runs out before service starts.
  * Selection rule when an agent becomes free (lowest-numbered free agent first)
    is configurable via params['policy'].
"""
import json
import heapq
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT = None


def _load_default():
    global _DEFAULT
    p = os.path.join(_HERE, "params.json")
    if os.path.exists(p):
        with open(p) as f:
            _DEFAULT = json.load(f)


_load_default()

PERIOD_LEN = 30.0


# ---------------------------------------------------------------- sampling helpers
def _sample_service(rng, params, agent):
    mu, sig = params["service"]["agents"][agent]
    return float(rng.lognormal(mu, sig))


def _sample_remaining_service(rng, params, agent, elapsed):
    """Remaining service given `elapsed` already received (conditional lognormal)."""
    mu, sig = params["service"]["agents"][agent]
    if elapsed <= 0:
        return float(rng.lognormal(mu, sig))
    from scipy.stats import norm
    z0 = (math.log(elapsed) - mu) / sig
    p0 = norm.cdf(z0)
    if p0 > 1 - 1e-12:
        return float(rng.exponential(1.0))
    u = p0 + (1 - p0) * rng.random()
    u = min(u, 1 - 1e-15)
    tot = math.exp(mu + sig * norm.ppf(u))
    return max(tot - elapsed, 1e-9)


def _sample_patience(rng, params, cls, waited=0.0):
    """Patience (total, from arrival) conditional on having already waited `waited`."""
    pa = params.get("patience")
    if not pa:
        return math.inf
    d = pa[cls]
    kind = d["dist"]
    if kind == "none":
        return math.inf
    if kind == "exp":
        return waited + float(rng.exponential(d["mean"]))
    if kind == "weibull":
        k, lam = d["k"], d["scale"]
        # conditional on T > waited
        s0 = (waited / lam) ** k
        e = float(rng.exponential(1.0))
        return lam * (s0 + e) ** (1.0 / k)
    raise ValueError(kind)


def _sample_arrivals(rng, params, cls, period):
    rate = params["arrivals"][cls][period]  # per minute
    out = []
    t = 0.0
    if rate <= 0:
        return out
    while True:
        t += float(rng.exponential(1.0 / rate))
        if t >= PERIOD_LEN:
            break
        out.append(t)
    return out


# ---------------------------------------------------------------- selection policy
def _select(queue, t, policy):
    """queue: list of live customer dicts in arrival order. Returns index or None."""
    if not queue:
        return None
    kind = policy.get("kind", "stated")
    if kind == "fcfs":
        return 0
    cut = policy.get("cutoff", 3.0)
    iS = iP = None
    for i, c in enumerate(queue):
        if c["cls"] == "S":
            if iS is None:
                iS = i
        else:
            if iP is None:
                iP = i
        if iS is not None and iP is not None:
            break
    if kind == "stated":
        if iS is not None and t - queue[iS]["arr"] >= cut - 1e-12:
            return iS
        if iP is not None:
            return iP
        return iS
    if kind in ("slifo_top", "slifo_any"):
        jS = None
        for i in range(len(queue) - 1, -1, -1):
            if queue[i]["cls"] == "S":
                jS = i
                break
        if kind == "slifo_top":
            if jS is not None and t - queue[jS]["arr"] >= cut - 1e-12:
                return jS
        else:
            for i in range(len(queue) - 1, -1, -1):
                c = queue[i]
                if c["cls"] == "S" and t - c["arr"] >= cut - 1e-12:
                    return i
        if iP is not None:
            return iP
        return jS
    if kind == "siro":
        Sidx = [i for i, c in enumerate(queue) if c["cls"] == "S"]
        jS = None
        if Sidx:
            jS = min(Sidx, key=lambda i: queue[i]["rnd"])
        if jS is not None and t - queue[jS]["arr"] >= cut - 1e-12:
            return jS
        if iP is not None:
            return iP
        return jS
    if kind in ("edf", "edf_check_oldest", "ljf"):
        Sidx = [i for i, c in enumerate(queue) if c["cls"] == "S"]
        jS = None
        if Sidx:
            if kind == "ljf":
                jS = max(Sidx, key=lambda i: queue[i].get("svc", 0.0))
            else:
                jS = min(Sidx, key=lambda i: queue[i]["ab"])
        chk = jS if kind != "edf_check_oldest" else iS
        if chk is not None and t - queue[chk]["arr"] >= cut - 1e-12:
            return jS
        if iP is not None:
            return iP
        return jS
    if kind == "edf_glob":
        Sidx = [i for i, c in enumerate(queue) if c["cls"] == "S"]
        jS = min(Sidx, key=lambda i: queue[i]["ab"]) if Sidx else None
        if jS is not None and t - queue[jS]["arr"] >= cut - 1e-12:
            return jS
        if iS is not None and (iP is None or iS < iP) and t - queue[iS]["arr"] >= cut - 1e-12:
            return iS
        if iP is not None:
            return iP
        return jS
    if kind == "fcfs_cut":
        # oldest customer overall; a Standard younger than the cutoff loses to Premium
        if iS is None:
            return iP
        if iP is None:
            return iS
        if iS < iP and t - queue[iS]["arr"] >= cut - 1e-12:
            return iS
        return iP
    if kind == "strictP":
        return iP if iP is not None else iS
    raise ValueError(kind)


# ---------------------------------------------------------------- main
def simulate_period(state, period, fixed, rng, params=None):
    if params is None:
        params = _DEFAULT
    fixed = fixed or {}
    policy = params.get("policy", {"kind": "stated", "cutoff": 3.0})
    if "cutoff_range" in params:
        lo, hi = params["cutoff_range"]
        cdraw = float(rng.uniform(lo, hi))
        policy = json.loads(json.dumps(policy))
        for pol in policy.get("per_agent", [policy]):
            if pol.get("kind") != "strictP":
                pol["cutoff"] = cdraw
    t0 = period * PERIOD_LEN
    brk = params.get("break")  # list of [agent, start_abs, end_abs]

    # arrivals
    arrs = []
    for cls, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
        lst = fixed.get(key)
        if lst is None:
            lst = _sample_arrivals(rng, params, cls, period)
        for a in lst:
            arrs.append((float(a), cls))
    arrs.sort()

    svc_fixed = fixed.get("service")
    svc_fixed = list(svc_fixed) if svc_fixed is not None else []
    k_svc = 0
    k_svc_total = [0]

    # agent availability windows (relative times)
    off = {}
    if brk:
        for ag, b0, b1 in brk:
            off[ag] = (b0 - t0, b1 - t0)

    def available(ag, t):
        if ag in off:
            b0, b1 = off[ag]
            return not (b0 - 1e-9 <= t < b1 - 1e-9)
        return True

    # servers
    free_at = [None] * 3  # None = idle; else completion time
    for j, s in enumerate(state["servers"]):
        if s is None:
            continue
        if s.get("total") is not None:
            rem = s["total"] - s["elapsed"]
        else:
            rem = _sample_remaining_service(rng, params, j, s["elapsed"])
        free_at[j] = max(rem, 0.0)

    # queue with patience
    queue = []
    events = []  # (time, seq, type, data)
    seq = 0
    for c in state["queue"]:
        cust = {"arr": float(c["arr"]), "cls": c["cls"], "alive": True, "rnd": float(rng.random())}
        pt = _sample_patience(rng, params, c["cls"], -cust["arr"])
        cust["ab"] = cust["arr"] + pt
        queue.append(cust)
        if pt < math.inf:
            heapq.heappush(events, (cust["ab"], seq, 2, cust)); seq += 1

    for j in range(3):
        if free_at[j] is not None:
            heapq.heappush(events, (free_at[j], seq, 0, j)); seq += 1
    for a, cls in arrs:
        heapq.heappush(events, (a, seq, 1, cls)); seq += 1
    for ag, (b0, b1) in off.items():
        if 0 <= b1 < PERIOD_LEN:
            heapq.heappush(events, (b1, seq, 3, ag)); seq += 1

    waits = {"P": [], "S": []}
    nab = {"P": 0, "S": 0}

    def dispatch(t):
        nonlocal k_svc, seq
        while True:
            live = [c for c in queue if c["alive"]]
            if not live:
                queue[:] = []
                return
            queue[:] = live
            ag = None
            for j in range(3):
                if free_at[j] is None and available(j, t):
                    ag = j
                    break
            if ag is None:
                return
            pol = policy
            if "per_agent" in policy:
                pol = policy["per_agent"][ag]
            i = _select(queue, t, pol)
            if i is None:
                return
            c = queue.pop(i)
            c["alive"] = False
            if t < PERIOD_LEN:
                waits[c["cls"]].append(t - c["arr"])
            k_svc_total[0] += 1
            if k_svc < len(svc_fixed):
                d = float(svc_fixed[k_svc]); k_svc += 1
            else:
                d = _sample_service(rng, params, ag)
            free_at[ag] = t + d
            heapq.heappush(events, (t + d, seq, 0, ag)); seq += 1

    dispatch(0.0)
    while events:
        t, _, typ, data = heapq.heappop(events)
        if t >= PERIOD_LEN:
            break
        if typ == 0:
            if free_at[data] is not None and abs(free_at[data] - t) < 1e-12:
                free_at[data] = None
        elif typ == 1:
            cust = {"arr": t, "cls": data, "alive": True, "rnd": float(rng.random())}
            pt = _sample_patience(rng, params, data, 0.0)
            cust["ab"] = t + pt
            queue.append(cust)
            if pt < math.inf:
                heapq.heappush(events, (cust["ab"], seq, 2, cust)); seq += 1
        elif typ == 2:
            if data["alive"]:
                data["alive"] = False
                nab[data["cls"]] += 1
            continue
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    out = {"y": (y1, y2)}
    if params.get("debug"):
        out["nab"] = nab
        out["nstart"] = k_svc_total[0]
        out["nq"] = sum(1 for c in queue if c["alive"] and c["arr"] < PERIOD_LEN)
    return out
