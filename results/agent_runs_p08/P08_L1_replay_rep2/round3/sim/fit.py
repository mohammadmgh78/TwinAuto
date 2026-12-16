"""Estimate the input models of the call-centre simulator from history.jsonl.

Input models (as named in the System description, Input models 1-3):
  1. Call arrivals : Poisson, one rate per type (P, S) per period (16 periods).
  2. Patience      : Weibull(shape, scale), censored MLE.
  3. Service       : lognormal(mu, sigma), MLE on log service times.

Only data_dir/history.jsonl is read.
"""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

PERIOD_MIN = 30.0
N_PERIODS = 16
DAY_MIN = PERIOD_MIN * N_PERIODS   # 480 minutes: end of recorded day
MATCH_TOL = 1e-4                   # starts/hangups times are rounded to 6 decimals


def _read_history(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _arrival_rates(rows, n_days):
    counts = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    for r in rows:
        p = int(r["period"])
        counts["P"][p] += len(r["arrivals_premium"])
        counts["S"][p] += len(r["arrivals_standard"])
    return {X: (counts[X] / (n_days * PERIOD_MIN)).tolist() for X in ("P", "S")}


def _patience_observations(rows):
    """Return (values, exact) for the Weibull patience model.

    exact=True : customer hung up after wait w        -> patience == w
    exact=False: customer started service after wait w -> patience > w
                 customer still waiting at end of day  -> patience > DAY_MIN - arr
    Matching: each start/hangup record gives the arrival time arr = t - w in
    absolute day minutes; it is matched to an arrival of the same type.
    """
    by_day = {}
    for r in rows:
        by_day.setdefault(r["day"], []).append(r)

    values, exact, classes = [], [], []
    n_unmatched_records = 0
    n_end_censored = 0
    n_starts = n_hangs = 0

    for day, drs in by_day.items():
        arr = {"P": [], "S": []}
        for r in drs:
            base = PERIOD_MIN * int(r["period"])
            arr["P"].extend(base + float(t) for t in r["arrivals_premium"])
            arr["S"].extend(base + float(t) for t in r["arrivals_standard"])

        A = {}
        used = {}
        for X in ("P", "S"):
            a = np.array(sorted(arr[X]), dtype=float)
            A[X] = a
            used[X] = np.zeros(len(a), dtype=bool)

        def match(X, v):
            a = A[X]
            if len(a) == 0:
                return False
            i = int(np.searchsorted(a, v))
            best, best_d = None, None
            for j in (i - 1, i):
                if 0 <= j < len(a) and not used[X][j]:
                    d = abs(a[j] - v)
                    if d <= MATCH_TOL and (best_d is None or d < best_d):
                        best, best_d = j, d
            if best is None:
                return False
            used[X][best] = True
            return True

        for r in drs:
            base = PERIOD_MIN * int(r["period"])
            for s in r["starts"]:
                t, X, _agent, w = float(s[0]), s[1], s[2], float(s[3])
                n_starts += 1
                if not match(X, base + t - w):
                    n_unmatched_records += 1
                values.append(w)
                exact.append(False)
                classes.append(X)
            for h in r["hangups"]:
                t, X, w = float(h[0]), h[1], float(h[2])
                n_hangs += 1
                if not match(X, base + t - w):
                    n_unmatched_records += 1
                values.append(w)
                exact.append(True)
                classes.append(X)

        for X in ("P", "S"):
            for j, a_val in enumerate(A[X]):
                if not used[X][j]:
                    n_end_censored += 1
                    values.append(DAY_MIN - a_val)
                    exact.append(False)
                    classes.append(X)

    counts = {
        "days": len(by_day),
        "starts": n_starts,
        "hangups": n_hangs,
        "censored_at_day_end": n_end_censored,
        "unmatched_records": n_unmatched_records,
    }
    return (np.array(values, dtype=float), np.array(exact, dtype=bool),
            np.array(classes, dtype=object), counts)


def _fit_weibull_censored(x, exact):
    """Right-censored Weibull MLE. Returns (shape, scale)."""
    x = np.maximum(x, 1e-6)
    lx = np.log(x)

    def nll(th):
        k = math.exp(th[0])
        lam = math.exp(th[1])
        z = (x / lam) ** k
        ll_exact = math.log(k) - math.log(lam) + (k - 1.0) * (lx - math.log(lam)) - z
        ll_cens = -z
        return -(np.sum(ll_exact[exact]) + np.sum(ll_cens[~exact]))

    th0 = np.array([0.0, math.log(max(np.mean(x), 1e-6))])
    res = minimize(nll, th0, method="Nelder-Mead",
                   options={"xatol": 1e-10, "fatol": 1e-12, "maxiter": 20000, "maxfev": 20000})
    k, lam = math.exp(res.x[0]), math.exp(res.x[1])
    return k, lam


def _fit_lognormal(s):
    s = np.maximum(np.asarray(s, dtype=float), 1e-9)
    ls = np.log(s)
    return float(np.mean(ls)), float(np.std(ls))   # MLE (ddof=0)


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(os.path.join(data_dir, "history.jsonl"))
    if not rows:
        raise ValueError("history.jsonl is empty")
    n_days = len({r["day"] for r in rows})

    # 1. Call arrivals
    rates = _arrival_rates(rows, n_days)

    # 2. Patience (censored Weibull)
    x, ex, cl, pcounts = _patience_observations(rows)
    pat = {}
    pat_counts = {}
    for X in ("P", "S"):
        m = cl == X
        shape, scale = _fit_weibull_censored(x[m], ex[m])
        pat[X] = {"family": "weibull", "shape": shape, "scale": scale}
        pat_counts[X] = {"observations": int(m.sum()), "exact": int(np.sum(ex[m])),
                         "censored": int(np.sum(~ex[m]))}

    # 3. Service requirements (lognormal)
    service = []
    for r in rows:
        service.extend(float(v) for v in r["service"])
    mu, sigma = _fit_lognormal(service)

    return {
        "arrival_rate": {"P": rates["P"], "S": rates["S"]},   # calls per minute, per period 0..15
        "patience": pat,   # one Weibull per type: "P" and "S"
        "service": {"family": "lognormal", "mu": mu, "sigma": sigma},
        "counts": {
            "days": n_days,
            "periods_per_day": N_PERIODS,
            "patience_observations": int(len(x)),
            "patience_by_type": pat_counts,
            "service_observations": len(service),
            **pcounts,
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps({k: v for k, v in params.items() if k != "arrival_rate"}, indent=2))
