"""Estimate the input models of the call-center simulator from per-period history.

Usage:  python sim/fit.py [data_dir]   -> writes sim/params.json

Findings from data/ that differ from the operations manager's description
:
  * Agent 2 takes a lunch break: no new calls in periods 5 and 6 (detected).
  * Customers abandon (exponential patience, class specific; Standard much less patient).
  * Call duration depends on whether the caller waited >= 3 min (log-mean jump),
    not on class. Mean ~3 min only for callers who did not wait.
  * The Standard-priority threshold is not a fixed 3 minutes: the oldest Standard
    caller is taken when its wait >= c + k * (wait of the oldest Premium caller)
    (c ~ 3 min, k ~ 0.4), i.e. the threshold grows when Premium callers wait long.
"""
import json
import math
import os
import sys

import numpy as np
from scipy import optimize, stats

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load(data_dir):
    recs = []
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    recs.sort(key=lambda r: (r["day"], r["period"]))
    return recs


def _isnum(v):
    return v is not None and not (isinstance(v, float) and math.isnan(v))


# --------------------------------------------------------------------------- arrivals
def fit_arrivals(recs):
    out = {}
    for cls, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
        rates = []
        for p in range(N_PERIODS):
            cnt = [len(r[key]) for r in recs if r["period"] == p]
            rates.append(float(np.mean(cnt)) / PERIOD_LEN if cnt else 0.0)
        out[cls] = rates
    return out


# --------------------------------------------------------------------------- service
def fit_service(recs, taus=(2.0, 2.5, 2.75, 3.0, 3.25, 3.5, 4.0)):
    """Lognormal service with log-mean mu_short (wait < tau) / mu_long (wait >= tau).

    Likelihood combines
      (a) customers in service at period starts: density of total given total > elapsed
          (removes length bias), with their known waiting time;
      (b) all services in periods in which every customer started without waiting
          (y1, y2 in {0, NaN}) -> short-wait group.
    """
    W, T, E = [], [], []
    for r in recs:
        for s in r["state"]["servers"]:
            if s and s.get("total") is not None and s["total"] > 0:
                W.append(-s["elapsed"] - s["arr"])
                T.append(s["total"])
                E.append(s["elapsed"])
    W, T, E = np.array(W), np.array(T), np.array(E)
    Z = []
    for r in recs:
        ys = [r["y1"], r["y2"]]
        if any(_isnum(v) for v in ys) and all((not _isnum(v)) or v == 0 for v in ys):
            Z += [x for x in r["service"] if x > 0]
    Z = np.log(np.array(Z)) if Z else np.zeros(0)
    lT = np.log(T) if len(T) else np.zeros(0)
    lE = np.log(np.maximum(E, 1e-12)) if len(E) else np.zeros(0)

    def nll(th, tau):
        m0, m1, ls = th
        s = math.exp(ls)
        val = 0.0
        if len(T):
            mu = np.where(W >= tau, m1, m0)
            val -= (stats.norm.logpdf(lT, mu, s) - stats.norm.logsf(lE, mu, s)).sum()
        if len(Z):
            val -= stats.norm.logpdf(Z, m0, s).sum()
        return val

    allsvc = np.log([x for r in recs for x in r["service"] if x > 0])
    x0 = [float(allsvc.mean()) - 0.2, float(allsvc.mean()) + 0.2, math.log(max(allsvc.std(), 0.1))]
    best = None
    for tau in taus:
        res = optimize.minimize(nll, x0, args=(tau,), method="Nelder-Mead",
                                options={"xatol": 1e-5, "fatol": 1e-6, "maxiter": 4000})
        if best is None or res.fun < best[0] - 1e-9:
            best = (res.fun, tau, res.x)
    _, tau, (m0, m1, ls) = best
    return {"mu_short": float(m0), "mu_long": float(m1), "sigma": float(math.exp(ls)), "tau": float(tau)}


# --------------------------------------------------------------------------- lunch
def fit_lunch(recs):
    """Detect an agent that is idle while customers wait at the start of a period on
    most days. Idle-with-queue at the start of period p means the agent was off during
    period p-1 (a break ending exactly at a period boundary shows up as idle too)."""
    n_srv = len(recs[0]["state"]["servers"])
    best = None
    flagged = {}
    for k in range(n_srv):
        for p in range(1, N_PERIODS):
            rows = [r for r in recs if r["period"] == p and len(r["state"]["queue"]) > 0]
            if len(rows) < 3:
                continue
            frac = np.mean([r["state"]["servers"][k] is None for r in rows])
            if frac >= 0.6:
                flagged.setdefault(k, []).append(p)
    if not flagged:
        return {"agent": -1, "periods": []}
    k = max(flagged, key=lambda a: len(flagged[a]))
    periods = sorted(set(p - 1 for p in flagged[k]))
    return {"agent": int(k), "periods": periods}


# --------------------------------------------------------------------------- simulation-based calibration
def _period_records(recs):
    out = []
    for i, r in enumerate(recs):
        nx = recs[i + 1] if i + 1 < len(recs) and recs[i + 1]["day"] == r["day"] \
            and recs[i + 1]["period"] == r["period"] + 1 else None
        if nx is None:
            continue
        n = len(r["state"]["queue"]) + len(r["arrivals_premium"]) + len(r["arrivals_standard"])
        d = n - len(r["service"]) - len(nx["state"]["queue"])
        qP = sum(c["cls"] == "P" for c in nx["state"]["queue"])
        qS = len(nx["state"]["queue"]) - qP
        out.append((r, d, qP, qS))
    return out


def _crps(samples, x):
    s = np.asarray([v for v in samples if not math.isnan(v)])
    if len(s) == 0:
        return float("nan")
    return float(np.mean(np.abs(s - x)) - 0.5 * np.mean(np.abs(s[:, None] - s[None, :])))


def _evaluate(params, prs, reps, seed, want_crps=True):
    import simulator as S
    rng = np.random.default_rng(seed)
    C, nC, L, QP, QS = 0.0, 0, 0.0, 0.0, 0.0
    for r, d, qP, qS in prs:
        fx = {k: r[k] for k in ("arrivals_premium", "arrivals_standard", "service")}
        outs = [S._simulate(r["state"], r["period"], fx, rng, params) for _ in range(reps)]
        if want_crps:
            ys = np.array([o["y"] for o in outs])
            for j, key in enumerate(("y1", "y2")):
                v = r[key]
                if not _isnum(v):
                    continue
                c = _crps(ys[:, j], v)
                if not math.isnan(c):
                    C += c
                    nC += 1
        L += np.mean([o["lost"]["P"] + o["lost"]["S"] for o in outs]) - d
        QP += np.mean([o["endq"].count("P") for o in outs]) - qP
        QS += np.mean([o["endq"].count("S") for o in outs]) - qS
    return (C / max(nC, 1)), L, QP, QS


def fit_behaviour(recs, base, verbose=False):
    """Fit abandonment rates (P, S) and the cutoff distribution by simulating every
    recorded period from its recorded state with its recorded arrivals/services."""
    prs = _period_records(recs)
    n = max(len(prs), 1)
    tot_d = sum(max(x[1], 0) for x in prs) + 1.0
    tot_qP = sum(x[2] for x in prs) + 1.0
    tot_qS = sum(x[3] for x in prs) + 1.0

    def mk(c_lo, c_hi, k, rP, rS):
        p = dict(base)
        p["abandon"] = {"rate_P": rP, "rate_S": rS}
        p["cutoff"] = {"uniform": [c_lo, c_hi], "slope": k}
        return p

    def moment_loss(res):
        _, L, QP, QS = res
        return (L / tot_d) ** 2 + (QP / tot_qP) ** 2 + (QS / tot_qS) ** 2

    def best_rates(c, k, rPs, rSs, reps=3, seed=1):
        best = None
        for rP in rPs:
            for rS in rSs:
                res = _evaluate(mk(c, c, k, rP, rS), prs, reps=reps, seed=seed, want_crps=False)
                m = moment_loss(res)
                if best is None or m < best[0]:
                    best = (m, rP, rS)
        return best

    # Dispatch rule: oldest Standard first if its wait >= c + k * (wait of oldest Premium).
    # Stage 1: abandonment rates that match losses and end-of-period queues at the
    # manager's rule (c=3, k=0) and at a middle relative rule; rates are re-tuned later.
    rP_grid = (0.0, 0.003, 0.006, 0.01, 0.015)
    rS_grid = (0.01, 0.02, 0.03, 0.04, 0.06)
    _, rP0, rS0 = best_rates(3.0, 0.4, rP_grid, rS_grid)
    if verbose:
        print("stage1", rP0, rS0, flush=True)
    # Stage 2: (c, k) by CRPS of (y1, y2) plus moment fit, with rates re-tuned locally.
    scored = []
    for c in (1.0, 2.0, 3.0, 4.0, 6.0):
        for k in (0.0, 0.2, 0.3, 0.4, 0.5, 0.7):
            loc = best_rates(c, k, sorted(set([rP0 * 0.6, rP0, rP0 * 1.5 + 0.001])),
                             (rS0 * 0.8, rS0, rS0 * 1.25), reps=2, seed=5)
            _, rP, rS = loc
            res = _evaluate(mk(c, c, k, rP, rS), prs, reps=8, seed=2)
            sc = res[0] + 2.0 * moment_loss(res)
            scored.append((sc, c, k, rP, rS))
            if verbose:
                print("stage2", c, k, rP, rS, [round(float(x), 3) for x in res], round(sc, 3), flush=True)
    scored.sort()
    _, c0, k0, rP, rS = scored[0]
    # Stage 3: local refinement of the rates.
    _, rP, rS = best_rates(c0, k0, (rP * 0.75, rP, rP * 1.33 + 0.0005), (rS * 0.85, rS, rS * 1.15), reps=5, seed=3)
    # Stage 4: residual variability of the threshold (uniform around c0), by CRPS.
    best = None
    for w in (0.0, 1.0, 2.0, 3.0, 5.0):
        lo, hi = max(0.0, c0 - w), c0 + w
        res = _evaluate(mk(lo, hi, k0, rP, rS), prs, reps=12, seed=4)
        sc = res[0] + 2.0 * moment_loss(res)
        if verbose:
            print("stage4", w, [round(float(x), 3) for x in res], round(sc, 3), flush=True)
        if best is None or sc < best[0] - 0.01:
            best = (sc, lo, hi)
    _, lo, hi = best
    return ({"rate_P": float(rP), "rate_S": float(rS)},
            {"uniform": [float(lo), float(hi)], "slope": float(k0)})


# --------------------------------------------------------------------------- main entry
def fit(data_dir, verbose=False) -> dict:
    """Estimate the input models from the files in data_dir. Return a JSON-serializable dict."""
    recs = _load(data_dir)
    params = {
        "n_agents": len(recs[0]["state"]["servers"]),
        "arrival_rate": fit_arrivals(recs),
        "service": fit_service(recs),
        "lunch": fit_lunch(recs),
        "S_order": "fifo",
    }
    if verbose:
        print("service", params["service"], "lunch", params["lunch"], flush=True)
    ab, cut = fit_behaviour(recs, params, verbose=verbose)
    params["abandon"] = ab
    params["cutoff"] = cut
    return params


if __name__ == "__main__":
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "..", "data")
    p = fit(data_dir, verbose=True)
    with open(os.path.join(_HERE, "params.json"), "w") as f:
        json.dump(p, f, indent=2)
    print(json.dumps(p, indent=2))
