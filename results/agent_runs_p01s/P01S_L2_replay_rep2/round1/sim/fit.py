"""Estimate the input models of the help-desk simulator.

Input models (from the System description, 'Input models'):
  1. Arrivals: Poisson process with piecewise-constant rate lambda_p per period p (p = 0..15).
     MLE: lambda_p = (arrivals in period p, balked included) / (total exposure of period p).
  2. Service requirements: lognormal, ln S ~ Normal(mu, sigma).
     MLE over all service requirements pooled over all periods:
     mu = mean(ln S), sigma = std(ln S) with ddof = 0.

Only the arrival times and service requirements of data/history.jsonl are used.
events.csv is not used.
"""
import json
import os
import sys

import numpy as np

PERIOD_LENGTH = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), "history.jsonl")

    arrival_counts = np.zeros(N_PERIODS, dtype=float)
    exposure = np.zeros(N_PERIODS, dtype=float)
    n_lines = np.zeros(N_PERIODS, dtype=int)
    services = []

    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f"period out of range: {p}")
            arrival_counts[p] += len(rec.get("arrivals") or [])  # balked customers included
            exposure[p] += PERIOD_LENGTH
            n_lines[p] += 1
            services.extend(float(s) for s in (rec.get("service") or []))

    lam = []
    for p in range(N_PERIODS):
        if exposure[p] > 0:
            lam.append(float(arrival_counts[p] / exposure[p]))
        else:
            lam.append(0.0)  # no data for this period: no arrivals simulated

    services_arr = np.asarray(services, dtype=float)
    if services_arr.size < 2:
        raise ValueError("not enough service requirements to fit the lognormal")
    if np.any(services_arr <= 0):
        raise ValueError("service requirements must be positive for a lognormal fit")
    log_s = np.log(services_arr)
    mu = float(log_s.mean())
    sigma = float(log_s.std(ddof=0))
    if not sigma > 0:
        raise ValueError("fitted sigma is not positive")

    return {
        "lambda": lam,  # lambda_0 .. lambda_15, customers per minute
        "mu": mu,
        "sigma": sigma,
        "n_arrivals_per_period": [int(x) for x in arrival_counts],
        "exposure_per_period": [float(x) for x in exposure],
        "n_service": int(services_arr.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(params, fh, indent=2)
    print(json.dumps({k: params[k] for k in ("lambda", "mu", "sigma", "n_service")}, indent=2))
