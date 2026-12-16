"""Estimate the input models of the help-desk simulator.

Input models (CLAUDE.md, System description, Input models 1 and 2):
  1. Arrivals: Poisson with one rate lambda_p per half-hour period p.
     MLE: number of arrivals in period p divided by the total observed minutes
     of period p (30 minutes per recorded day that has period p).
  2. Service requirements: lognormal, log X ~ Normal(mu, sigma).
     MLE: mean and standard deviation (divisor n) of log(service requirement),
     pooled over all recorded service requirements and all periods.

Only the recorded inputs (arrival times, service requirements) are used.
The event log is not used.
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Returns a JSON-serializable dict with:
      lambda_per_min : list of 16 arrival rates (arrivals per minute), one per period
      mu, sigma      : lognormal parameters of the service requirement
    plus some bookkeeping counts.
    """
    rows = _read_history(data_dir)

    n_arr = np.zeros(N_PERIODS, dtype=np.int64)
    days_seen = [set() for _ in range(N_PERIODS)]
    services = []

    for r in rows:
        p = int(r["period"])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f"period out of range: {p}")
        days_seen[p].add(r["day"])
        n_arr[p] += len(r["arrivals"])
        services.extend(float(x) for x in r["service"])

    n_days = np.array([len(d) for d in days_seen], dtype=np.int64)
    observed_minutes = PERIOD_MINUTES * n_days
    if np.any(observed_minutes <= 0):
        missing = [p for p in range(N_PERIODS) if observed_minutes[p] <= 0]
        raise ValueError(f"no recorded minutes for periods {missing}")
    lam = n_arr / observed_minutes

    services = np.asarray(services, dtype=float)
    if services.size == 0 or np.any(services <= 0):
        raise ValueError("service requirements must be non-empty and positive")
    log_s = np.log(services)
    mu = float(log_s.mean())
    sigma = float(log_s.std(ddof=0))

    return {
        "model": "piecewise-constant Poisson arrivals; lognormal service requirements",
        "lambda_per_min": [float(x) for x in lam],
        "mu": mu,
        "sigma": sigma,
        "n_days_per_period": [int(x) for x in n_days],
        "n_arrivals_per_period": [int(x) for x in n_arr],
        "n_service_requirements": int(services.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out_path = os.path.join(here, "params.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(f"wrote {out_path}")
    print(json.dumps(params, indent=2))
