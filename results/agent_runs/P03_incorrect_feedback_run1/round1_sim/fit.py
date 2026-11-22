"""Fit input models and the queue-selection rule of the call-center simulator.

Findings from the data (which differ from the manager's description):
  * Service times are lognormal (mean ~3, CV ~0.5), not exponential.
  * Priority is not strict: when an agent frees up and both classes are
    waiting, the oldest Standard customer is taken iff
        wait_of_oldest_S + c * n_S_waiting > T_day,
    where c (~0.5) is common to all days and the threshold T_day is constant
    within a day but varies from day to day. Within each day of the data this
    rule separates the decisions perfectly. T_day is modelled as Normal, fitted
    by interval-censored maximum likelihood.
  * Arrivals of each class: Poisson, rate constant within each half-hour period.
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load(data_dir):
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        H = [json.loads(l) for l in f if l.strip()]
    E = pd.read_csv(os.path.join(data_dir, "events.csv"))
    return H, E


def _arrival_rates(H):
    rates = {}
    for key, name in (("arrivals_premium", "P"), ("arrivals_standard", "S")):
        r = []
        for p in range(N_PERIODS):
            c = [len(h[key] or []) for h in H if h["period"] == p]
            r.append(float(np.mean(c)) / PERIOD_LEN if c else 0.0)
        rates[name] = r
    return rates


def _service(H):
    s = np.concatenate([np.asarray(h["service"] or [], float) for h in H])
    s = s[s > 0]
    ls = np.log(s)
    return {"dist": "lognormal", "mu": float(ls.mean()), "sigma": float(ls.std(ddof=0))}


def _decisions(H, E):
    """Rebuild queue contents from the event log; return the decisions where
    both classes were waiting when an agent started a call."""
    hist = {(h["day"], h["period"]): h for h in H}
    E = E.sort_index(kind="stable")
    rows = []
    for (d, p), g in E.groupby(["day", "period"], sort=False):
        h = hist.get((d, p))
        if h is None:
            continue
        q = {}
        for i, c in enumerate(h["state"]["queue"]):
            q[-1 - i] = (float(c["arr"]), c["cls"])
        for ev, t, cid, cls in zip(g["event"].values, g["time"].values,
                                   g["customer"].values, g["class"].values):
            if ev == "arrive":
                q[cid] = (float(t), cls)
            elif ev == "start":
                if cid not in q:
                    continue
                a, c = q.pop(cid)
                P = [v[0] for v in q.values() if v[1] == "P"]
                S = [v[0] for v in q.values() if v[1] == "S"]
                if c == "P":
                    P.append(a)
                else:
                    S.append(a)
                if P and S:
                    rows.append((float(d), 1.0 if c == "S" else 0.0, t - min(S), float(len(S))))
    return np.array(rows, float).reshape(-1, 4)


def _day_errors(D, c):
    """Misclassifications with the best threshold per day, for weight c."""
    err = 0
    for d in np.unique(D[:, 0]):
        g = D[D[:, 0] == d]
        sc = g[:, 2] + c * g[:, 3]
        o = np.argsort(sc)
        y = g[o, 1]
        # threshold between positions k-1 and k: errors = #S below + #P above
        sb = np.r_[0, np.cumsum(y)]
        pa = np.r_[np.cumsum((1 - y)[::-1])[::-1], 0]
        err += int(np.min(sb + pa))
    return err


def _threshold_rule(D):
    default = {"model": "threshold", "c": 0.5, "T_mu": 1e6, "T_sd": 1e-6,
               "n_decisions": int(len(D))}  # strict priority fallback
    if len(D) == 0 or D[:, 1].sum() == 0:
        return default
    grid = np.round(np.arange(0.0, 2.0001, 0.01), 4)
    errs = np.array([_day_errors(D, c) for c in grid])
    best = grid[errs == errs.min()]
    # middle of the longest run of best values
    runs, cur = [], [best[0]]
    for v in best[1:]:
        if v - cur[-1] < 0.0101:
            cur.append(v)
        else:
            runs.append(cur); cur = [v]
    runs.append(cur)
    run = max(runs, key=len)
    c = float(np.median(run))

    # per-day censoring intervals for T_day
    lo_l, hi_l = [], []
    for d in np.unique(D[:, 0]):
        g = D[D[:, 0] == d]
        sc = g[:, 2] + c * g[:, 3]
        y = g[:, 1]
        lo = sc[y == 0].max() if (y == 0).any() else -np.inf
        hi = sc[y == 1].min() if (y == 1).any() else np.inf
        if lo >= hi:  # not separable: use best split point
            o = np.argsort(sc); ys = y[o]; ss = sc[o]
            sb = np.r_[0, np.cumsum(ys)]
            pa = np.r_[np.cumsum((1 - ys)[::-1])[::-1], 0]
            k = int(np.argmin(sb + pa))
            lo = ss[k - 1] if k > 0 else -np.inf
            hi = ss[k] if k < len(ss) else np.inf
            if lo >= hi:
                m = 0.5 * (lo + hi); lo, hi = m - 1e-3, m + 1e-3
        lo_l.append(lo); hi_l.append(hi)
    lo_a, hi_a = np.array(lo_l), np.array(hi_l)
    fin = np.r_[lo_a[np.isfinite(lo_a)], hi_a[np.isfinite(hi_a)]]
    m0 = float(np.mean(fin)) if len(fin) else 5.0

    def nll(th):
        mu, ls = th
        sd = np.exp(ls)
        p = norm.cdf((hi_a - mu) / sd) - norm.cdf((lo_a - mu) / sd)
        return -np.sum(np.log(np.maximum(p, 1e-300)))

    r = minimize(nll, [m0, 0.0], method="Nelder-Mead")
    mu, sd = float(r.x[0]), float(np.exp(r.x[1]))
    mids = [0.5 * (a + b) for a, b in zip(lo_l, hi_l) if np.isfinite(a) and np.isfinite(b)]
    return {"model": "threshold", "c": c, "T_mu": mu, "T_sd": sd,
            "n_decisions": int(len(D)), "T_day_midpoints": [float(x) for x in mids]}


def fit(data_dir) -> dict:
    H, E = _load(data_dir)
    D = _decisions(H, E)
    return {
        "arrival_rates": _arrival_rates(H),
        "service": _service(H),
        "selection": _threshold_rule(D),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
