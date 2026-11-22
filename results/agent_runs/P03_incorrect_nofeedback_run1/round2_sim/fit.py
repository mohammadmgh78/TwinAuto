"""Estimate input models from a data folder (history.jsonl + events.csv format).

Findings on data/ (days 1-15) that deviate from the manager's description:
  * Service times are NOT exponential: CV ~ 0.5, lognormal fits well
    (KS p ~ 0.9), mean ~ 3 min, same for both classes and all agents.
  * Premium priority is NOT strict.  Each Standard customer gets "promoted"
    once its own wait exceeds a personal threshold tau ~ Uniform(a, b)
    (a ~ 1.4, b ~ 6.0 min).  When an agent frees up and both classes wait,
    the head-of-line Standard customer is taken iff some waiting Standard
    customer has been promoted; otherwise the oldest Premium.  FCFS within
    class and lowest-numbered free agent both hold in 100% of the log.
"""
import csv
import json
import math
import os

import numpy as np

PERIOD_LEN = 30.0
N_PERIODS = 16


def _load_history(data_dir):
    hist = []
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                hist.append(json.loads(line))
    return hist


def _contested_decisions(data_dir, hist):
    """Reconstruct, for every service start where both classes were waiting,
    the outcome (1 = Premium taken) and, for each waiting Standard customer,
    (current wait, wait at the last Premium-chosen decision it witnessed)."""
    path = os.path.join(data_dir, "events.csv")
    if not os.path.exists(path):
        return []
    by_dp = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            key = (int(r["day"]), int(r["period"]))
            by_dp.setdefault(key, []).append(r)
    H = {(int(h["day"]), int(h["period"])): h for h in hist}
    recs = []
    last = {}
    for key in sorted(by_dp):
        d, p = key
        h = H.get(key)
        waiting = {}
        if h is not None:
            for k, c in enumerate(h["state"].get("queue", [])):
                waiting[-(k + 1)] = (round(p * PERIOD_LEN + float(c["arr"]), 4), c["cls"])
        for r in by_dp[key]:  # file order = chronological order
            T = p * PERIOD_LEN + float(r["time"])
            cid = int(r["customer"])
            if r["event"] == "arrive":
                waiting[cid] = (round(T, 4), r["class"])
            elif r["event"] == "start":
                Ss = {a: T - a for a, c in waiting.values() if c == "S"}
                nP = sum(1 for a, c in waiting.values() if c == "P")
                if Ss and nP:
                    y = 1 if r["class"] == "P" else 0
                    recs.append((y, [(w, last.get((d, a), 0.0)) for a, w in Ss.items()]))
                    if y == 1:
                        for a, w in Ss.items():
                            last[(d, a)] = w
                waiting.pop(cid, None)
    return recs


def _fit_uniform_threshold(recs):
    if not recs:
        return None
    w = np.array([x for _, it in recs for x in it], dtype=float)
    idx = np.concatenate([[k] * len(it) for k, (_, it) in enumerate(recs)])
    ys = np.array([y for y, _ in recs])
    if ys.min() == 1:  # Premium always chosen -> strict priority
        return None

    def nll(a, b):
        def logsf(x):
            return np.log(np.clip(1 - (np.clip(x, a, b) - a) / (b - a), 1e-300, 1))
        lp = np.bincount(idx, weights=logsf(w[:, 0]) - logsf(w[:, 1]), minlength=len(recs))
        lp = np.minimum(lp, -1e-12)
        return -(lp[ys == 1].sum() + np.log1p(-np.exp(lp[ys == 0])).sum())

    hi = float(max(w[:, 0].max(), 1.0)) + 1.0
    best = (math.inf, 0.0, hi)
    for a in np.arange(0.0, hi, 0.1):
        for b in np.arange(a + 0.1, hi + 2.0, 0.1):
            v = nll(a, b)
            if v < best[0]:
                best = (v, a, b)
    _, a0, b0 = best
    for a in np.arange(max(a0 - 0.15, 0.0), a0 + 0.15, 0.01):
        for b in np.arange(b0 - 0.15, b0 + 0.15, 0.01):
            if b > a:
                v = nll(a, b)
                if v < best[0]:
                    best = (v, a, b)
    return {"dist": "uniform", "a": float(best[1]), "b": float(best[2]),
            "n_decisions": int(len(recs))}


def _fit_normal_threshold(recs):
    """Normal(mean, sd) promotion threshold; approximate sequential likelihood.
    (A particle-filter likelihood on data/ preferred Normal over Uniform by
    ~13 log-lik units; the approximate MLE is within MC noise of its optimum.)"""
    if not recs:
        return None
    from scipy.optimize import minimize
    from scipy.special import log_ndtr
    w = np.array([x for _, it in recs for x in it], dtype=float)
    idx = np.concatenate([[k] * len(it) for k, (_, it) in enumerate(recs)])
    ys = np.array([y for y, _ in recs])
    if ys.min() == 1:
        return None

    def nll(th):
        m, s = th[0], abs(th[1]) + 1e-6
        lsf = lambda x: log_ndtr(-(x - m) / s)
        lp = np.bincount(idx, weights=lsf(w[:, 0]) - lsf(w[:, 1]), minlength=len(recs))
        lp = np.minimum(lp, -1e-12)
        return -(lp[ys == 1].sum() + np.log1p(-np.exp(lp[ys == 0])).sum())

    x0 = [float(np.median(w[:, 0])) + 1.0, 1.0]
    r = minimize(nll, x0, method="Nelder-Mead",
                 options=dict(maxiter=4000, xatol=1e-5, fatol=1e-6))
    return {"dist": "normal", "mean": float(r.x[0]), "sd": float(abs(r.x[1])),
            "n_decisions": int(len(recs)), "nll": float(r.fun)}


def fit(data_dir) -> dict:
    hist = _load_history(data_dir)

    # arrival rates: Poisson MLE per period and class (count / exposure)
    cnt = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    n_obs = np.zeros(N_PERIODS)
    durs = []
    for h in hist:
        p = int(h["period"])
        n_obs[p] += 1
        cnt["P"][p] += len(h.get("arrivals_premium") or [])
        cnt["S"][p] += len(h.get("arrivals_standard") or [])
        durs.extend(float(x) for x in (h.get("service") or []))
    rates = {}
    tot_obs = max(n_obs.sum(), 1)
    for c in ("P", "S"):
        overall = cnt[c].sum() / (tot_obs * PERIOD_LEN)
        rates[c] = [float(cnt[c][p] / (n_obs[p] * PERIOD_LEN)) if n_obs[p] > 0 else float(overall)
                    for p in range(N_PERIODS)]

    # service: lognormal MLE
    x = np.array([d for d in durs if d > 0])
    if len(x) >= 2:
        lx = np.log(x)
        service = {"dist": "lognormal", "mu": float(lx.mean()), "sigma": float(lx.std(ddof=1)),
                   "mean_obs": float(x.mean()), "n": int(len(x))}
    else:
        service = {"dist": "lognormal", "mu": math.log(3.0) - 0.5 * math.log(1.25),
                   "sigma": math.sqrt(math.log(1.25)), "n": int(len(x))}

    # Standard-customer promotion threshold (aging priority)
    recs = _contested_decisions(data_dir, hist)
    promote = _fit_normal_threshold(recs)

    return {"arrival_rate": rates, "service": service, "promotion": promote,
            "period_len": PERIOD_LEN, "n_periods": N_PERIODS}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=2)
    print(json.dumps({k: p[k] for k in ("service", "promotion")}, indent=2))
