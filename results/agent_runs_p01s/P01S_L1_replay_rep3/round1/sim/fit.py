"""Estimate the help-desk input models from a data folder (same format as data/).

Models (from the System description, Input models):
  * Arrivals: piecewise-constant-rate Poisson process, one rate per period index
    (16 rates), lambda_p = arrivals in period p / (30 min * days with period p).
  * Service requirements: lognormal, one for both servers and all periods,
    fitted by maximum likelihood (mean and sd of the log of the requirements).
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))


def fit(data_dir):
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, "history.jsonl")

    arrival_counts = np.zeros(N_PERIODS, dtype=float)
    days_by_period = [set() for _ in range(N_PERIODS)]
    services = []

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            arrival_counts[p] += len(rec["arrivals"])
            days_by_period[p].add(rec["day"])
            services.extend(float(s) for s in rec["service"])

    days_per_period = np.array([len(d) for d in days_by_period], dtype=float)
    rates = np.zeros(N_PERIODS, dtype=float)
    for p in range(N_PERIODS):
        if days_per_period[p] > 0:
            rates[p] = arrival_counts[p] / (PERIOD_MINUTES * days_per_period[p])

    s = np.asarray(services, dtype=float)
    if s.size == 0 or np.any(s <= 0):
        raise ValueError("service requirements must be non-empty and strictly positive")
    log_s = np.log(s)
    mu = float(np.mean(log_s))                    # MLE of the log-mean
    sigma = float(np.sqrt(np.mean((log_s - mu) ** 2)))  # MLE of the log-sd (ddof=0)

    return {
        "arrival_rate_per_min": [float(r) for r in rates],
        "service_lognormal": {"mu": mu, "sigma": sigma},
        "fit_info": {
            "arrival_counts_per_period": [float(c) for c in arrival_counts],
            "days_per_period": [int(d) for d in days_per_period],
            "n_service_obs": int(s.size),
        },
    }


if __name__ == "__main__":
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(_HERE), "data")
    params = fit(data_dir)
    out_path = os.path.join(_HERE, "params.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out_path)
    print(json.dumps({k: v for k, v in params.items() if k != "fit_info"}, indent=2))
