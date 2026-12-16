"""Estimate the input models of the call-centre simulator from history.jsonl.

Input models (as named in the System description):
  * Premium and Standard arrivals: Poisson, one rate per period (16 rates each),
    the same on every day. Estimated as arrivals / (number of days * 30 min).
  * Patience: one Weibull distribution for both types, every period and day.
    Estimated by maximum likelihood with right-censoring:
      - a customer who hung up after waiting w gives an exact observation w;
      - a customer who started service after waiting w gives a censored
        observation w (its patience exceeds w).
    Customers with a wait of 0 carry no information and are skipped.
  * Service times: one lognormal distribution for both types, all agents, every
    period and every day. Estimated by maximum likelihood from the recorded
    service requirements.

Only history.jsonl is read (events.csv is not needed for the parameters).
"""

import json
import math
import os
import sys

import numpy as np
from scipy import optimize

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _fit_weibull_censored(exact, censored):
    """MLE of Weibull(shape k, scale lam) with right-censored observations.

    log-lik = sum_exact [log k - log lam + (k-1) log(x/lam) - (x/lam)^k]
              - sum_censored (c/lam)^k
    """
    exact = np.asarray(exact, dtype=float)
    censored = np.asarray(censored, dtype=float)
    if exact.size == 0:
        raise ValueError("no exact patience observations (hang-ups with wait > 0)")

    def neg_loglik(theta):
        k = math.exp(theta[0])
        lam = math.exp(theta[1])
        z = exact / lam
        ll = np.sum(math.log(k) - math.log(lam) + (k - 1.0) * np.log(z) - z ** k)
        if censored.size:
            ll -= np.sum((censored / lam) ** k)
        return -ll

    all_obs = np.concatenate([exact, censored])
    theta0 = np.array([0.0, math.log(float(np.mean(all_obs)))])
    res = optimize.minimize(neg_loglik, theta0, method="Nelder-Mead",
                            options={"xatol": 1e-10, "fatol": 1e-10, "maxiter": 20000})
    res = optimize.minimize(neg_loglik, res.x, method="Nelder-Mead",
                            options={"xatol": 1e-10, "fatol": 1e-10, "maxiter": 20000})
    k = float(math.exp(res.x[0]))
    lam = float(math.exp(res.x[1]))
    return k, lam, bool(res.success)


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)
    if not rows:
        raise ValueError("history.jsonl is empty")

    days = {r["day"] for r in rows}
    n_days = len(days)

    # --- Arrivals: one Poisson rate per period and type (per minute) ---
    counts = {"P": [0] * N_PERIODS, "S": [0] * N_PERIODS}
    for r in rows:
        p = int(r["period"])
        counts["P"][p] += len(r.get("arrivals_premium", []))
        counts["S"][p] += len(r.get("arrivals_standard", []))
    rate = {
        T: [counts[T][p] / (n_days * PERIOD_MINUTES) for p in range(N_PERIODS)]
        for T in ("P", "S")
    }

    # --- Patience: censored Weibull ---
    exact, censored = [], []
    for r in rows:
        for h in r.get("hangups", []):
            w = float(h[2])
            if w > 0.0:
                exact.append(w)
        for s in r.get("starts", []):
            w = float(s[3])
            if w > 0.0:
                censored.append(w)
    shape, scale, pat_ok = _fit_weibull_censored(exact, censored)

    # --- Service: lognormal MLE ---
    svc = []
    for r in rows:
        svc.extend(float(x) for x in r.get("service", []))
    svc = np.asarray([x for x in svc if x > 0.0], dtype=float)
    if svc.size < 2:
        raise ValueError("not enough service observations")
    logs = np.log(svc)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "n_days": int(n_days),
        "arrival_rate": rate,  # per minute, rate["P"][period], rate["S"][period]
        "patience": {
            "family": "weibull",
            "shape": shape,
            "scale": scale,
            "n_exact": int(len(exact)),
            "n_censored": int(len(censored)),
            "optimizer_success": pat_ok,
        },
        "service": {
            "family": "lognormal",
            "mu": mu,
            "sigma": sigma,
            "n": int(svc.size),
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "params.json")
    params = fit(data_dir)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
