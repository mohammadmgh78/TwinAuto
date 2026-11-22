"""Estimate the input models of the call-center simulator from per-period history.

Findings from data/ (days 1-15) that shape this model (they differ from the
operations manager's description):
  * Service durations depend on the AGENT, not the class: Agents 1 and 2 have a
    mean of about 3.7 min, Agent 3 about 5.8 min (lognormal in each case).
    Estimated from the in-service customers in the recorded states (length-biased
    sample: a size-biased lognormal(mu, s) is lognormal(mu + s^2, s)).
  * Agent 2 takes a scheduled break: it is never busy at the start of some
    mid-day periods although customers wait, and throughput drops one period
    earlier. Detected automatically.
  * Standard customers abandon the queue (Premium never do). Patience is
    exponential; its mean is calibrated so that the simulated number of
    abandonments matches the customer balance in the data
    (queue + arrivals - starts - next queue).
  * Arrivals: Poisson, piecewise-constant rate per half-hour period and class.
"""
import glob
import json
import math
import os

import numpy as np

PERIOD_LEN = 30.0


def _load(data_dir):
    rows = []
    for fn in sorted(glob.glob(os.path.join(data_dir, "*.jsonl"))):
        with open(fn) as f:
            for line in f:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    rows.sort(key=lambda r: (r["day"], r["period"]))
    return rows


def _arrival_rates(rows):
    days = sorted(set(r["day"] for r in rows))
    nper = 16
    cnt = {"P": np.zeros(nper), "S": np.zeros(nper)}
    ndays = np.zeros(nper)
    for r in rows:
        p = r["period"]
        cnt["P"][p] += len(r["arrivals_premium"])
        cnt["S"][p] += len(r["arrivals_standard"])
        ndays[p] += 1
    ndays[ndays == 0] = 1
    return {c: list(cnt[c] / ndays / PERIOD_LEN) for c in cnt}


def _service_by_agent(rows):
    logs = {0: [], 1: [], 2: []}
    for r in rows:
        for j, s in enumerate(r["state"]["servers"]):
            if s is not None and s.get("total"):
                logs[j].append(math.log(s["total"]))
    allserv = np.log(np.concatenate([r["service"] for r in rows if r["service"]]))
    out = []
    for j in range(3):
        l = np.array(logs[j])
        if len(l) >= 10:
            sig = float(l.std(ddof=1))
            mu = float(l.mean() - sig ** 2)
        else:
            sig = float(allserv.std(ddof=1))
            mu = float(allserv.mean())
        out.append([mu, sig])
    # The started-service durations in the history are an unbiased sample of the
    # agent mixture; shift all log-means by a common amount so that the
    # throughput-weighted mixture mean matches their sample mean.
    means = np.array([math.exp(m + s * s / 2) for m, s in out])
    avail = np.ones(3)
    for j, b0, b1 in _detect_break(rows):
        avail[j] = 1.0 - (b1 - b0) / (16 * PERIOD_LEN)
    w = avail / means
    w = w / w.sum()
    target = float(np.exp(allserv).mean())
    shift = math.log(target / float((w * means).sum()))
    return [[m + shift, s] for m, s in out]


def _detect_break(rows):
    """Agents that are idle at a period start on every day while customers wait."""
    nper = 16
    brk = []
    for j in range(3):
        off = []
        for p in range(1, nper):
            rs = [r for r in rows if r["period"] == p]
            if not rs:
                continue
            idle_wait = sum(1 for r in rs if r["state"]["servers"][j] is None and len(r["state"]["queue"]) > 0)
            busy = sum(1 for r in rs if r["state"]["servers"][j] is not None)
            if busy == 0 and idle_wait >= max(2, 0.5 * len(rs)):
                off.append(p)
        if off:
            # contiguous block; the agent stops taking calls one period before the
            # first idle snapshot (finishing the call in progress) and is back at
            # the last idle snapshot.
            p0, p1 = min(off), max(off)
            brk.append([j, PERIOD_LEN * (p0 - 1), PERIOD_LEN * p1])
    return brk


def _balance(rows):
    nxt = {}
    for a, b in zip(rows, rows[1:]):
        if a["day"] == b["day"] and b["period"] == a["period"] + 1:
            nxt[(a["day"], a["period"])] = b["state"]
    sel, tot = [], 0
    for r in rows:
        ns = nxt.get((r["day"], r["period"]))
        if ns is None:
            continue
        d = (len(r["state"]["queue"]) + len(r["arrivals_premium"]) + len(r["arrivals_standard"])
             - len(r["service"]) - len(ns["queue"]))
        tot += d
        sel.append(r)
    return sel, tot


def _calibrate_patience(rows, params, target, sel):
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import simulator as SIM

    def count(mean, seed=12345):
        p = json.loads(json.dumps(params))
        p["patience"] = {"P": {"dist": "none"}, "S": {"dist": "exp", "mean": mean}}
        p["debug"] = 1
        rng = np.random.default_rng(seed)
        n = 0
        for r in sel:
            fx = {"arrivals_premium": r["arrivals_premium"], "arrivals_standard": r["arrivals_standard"],
                  "service": r["service"]}
            o = SIM.simulate_period(r["state"], r["period"], fx, rng, p)
            n += o["nab"]["S"]
        return n

    if target <= 0:
        return 1e6
    lo, hi = math.log(1.0), math.log(400.0)
    # abandon count decreases with mean patience
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        if count(math.exp(mid)) > target:
            lo = mid
        else:
            hi = mid
    return float(math.exp(0.5 * (lo + hi)))


def fit(data_dir) -> dict:
    rows = _load(data_dir)
    params = {
        "arrivals": _arrival_rates(rows),
        "service": {"agents": _service_by_agent(rows)},
        "break": _detect_break(rows),
        "policy": {"per_agent": [
            {"kind": "edf", "cutoff": 3.0},
            {"kind": "edf", "cutoff": 3.0},
            {"kind": "strictP"},
        ]},
        "patience": {"P": {"dist": "none"}, "S": {"dist": "exp", "mean": 14.0}},
    }
    sel, target = _balance(rows)
    best = None
    for cut in (2.5, 3.0, 3.5, 4.0, 4.5):
        p = json.loads(json.dumps(params))
        for a in p["policy"]["per_agent"][:2]:
            a["cutoff"] = cut
        p["patience"]["S"]["mean"] = _calibrate_patience(rows, p, target, sel)
        sc = _pit_score(rows, p)
        if best is None or sc < best[0]:
            best = (sc, p)
    return best[1]


def _pit_score(rows, params, nrep=20, seed=777):
    """Misfit of the recorded outputs vs the model replayed with all inputs fixed
    (mean absolute deviation of sorted PIT values from uniform, both outputs)."""
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import simulator as SIM
    rng = np.random.default_rng(seed)
    pits = ([], [])
    for r in rows:
        fx = {"arrivals_premium": r["arrivals_premium"], "arrivals_standard": r["arrivals_standard"],
              "service": r["service"]}
        ys = np.array([SIM.simulate_period(r["state"], r["period"], fx, rng, params)["y"] for _ in range(nrep)], float)
        for k, o in enumerate((r["y1"], r["y2"])):
            if o is None or (isinstance(o, float) and math.isnan(o)):
                continue
            v = ys[:, k]
            v = v[~np.isnan(v)]
            if len(v) == 0:
                continue
            pits[k].append(((v < o).sum() + rng.random() * ((v == o).sum() + 1)) / (len(v) + 1))
    tot = 0.0
    for pk in pits:
        p = np.sort(np.array(pk))
        n = len(p)
        if n:
            tot += float(np.abs(p - (np.arange(n) + 0.5) / n).mean())
    return tot


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=1)
    print(json.dumps(p, indent=1))
