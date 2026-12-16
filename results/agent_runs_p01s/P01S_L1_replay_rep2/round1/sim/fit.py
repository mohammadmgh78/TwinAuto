"""Estimate the input models of the help desk simulation from history.jsonl.

Input models (System description, Input models 1 and 2):
  1. Arrivals: Poisson process with one constant rate lambda_p per period p.
     MLE: total arrivals in period p / total minutes of period p observed.
  2. Service requirements: lognormal, ln S ~ Normal(mu, sigma), pooled over
     servers and periods. MLE: mean and (ML, ddof=0) std of ln S.

Only the recorded inputs (arrivals, service) are used.
"""

import json
import math
import os

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), "history.jsonl")

    days = [0] * N_PERIODS          # number of observed days per period
    arrivals = [0] * N_PERIODS      # total arrivals (including balks) per period
    services = []                   # all service requirements, pooled

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            days[p] += 1
            arrivals[p] += len(rec["arrivals"])
            services.extend(float(s) for s in rec["service"])

    rates = []
    for p in range(N_PERIODS):
        minutes = PERIOD_MINUTES * days[p]
        rates.append(float(arrivals[p]) / minutes if minutes > 0 else 0.0)

    log_s = np.log(np.asarray(services, dtype=float))
    mu = float(log_s.mean())
    sigma = float(log_s.std(ddof=0))

    return {
        "arrival_rate": rates,          # lambda_p, customers per minute, p = 0..15
        "mu": mu,                       # lognormal location of service requirement
        "sigma": sigma,                 # lognormal scale of service requirement
        "period_minutes": PERIOD_MINUTES,
        "n_periods": N_PERIODS,
        "n_days": max(days),
        "n_service": len(services),
    }


if __name__ == "__main__":
    import sys

    out = fit(sys.argv[1] if len(sys.argv) > 1 else "data")
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))
