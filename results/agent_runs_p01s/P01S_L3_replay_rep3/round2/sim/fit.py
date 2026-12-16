"""Estimate the input models of the help-desk simulator from a data folder.

Input models (System description, *Input models*):
  1. Arrivals: one Poisson rate per period p,
     lambda_p = (total arrivals in period p over all days) / (30 * number of days).
  2. Service requirements: lognormal with location 0, exp(mu + sigma Z), with mu and sigma
     fitted by maximum likelihood (mean and std of the logs, ddof=0) over all service
     requirements in the data, common to both servers and all periods.
  3. Remaining service at t_start: uses the fitted mu, sigma (no estimation needed).

Only history.jsonl is used. The event log is not used for fitting.
"""
import json
import os

import numpy as np

PERIODS = 16
PERIOD_LENGTH = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))

    days = set()
    arrival_counts = np.zeros(PERIODS, dtype=float)
    services = []
    for r in rows:
        days.add(r["day"])
        p = int(r["period"])
        if not 0 <= p < PERIODS:
            raise ValueError(f"period out of range: {p}")
        arrival_counts[p] += len(r["arrivals"])
        services.extend(float(x) for x in r["service"])

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days in history.jsonl")
    lam = arrival_counts / (PERIOD_LENGTH * n_days)

    svc = np.asarray(services, dtype=float)
    if svc.size == 0:
        raise ValueError("no service requirements in history.jsonl")
    if np.any(svc <= 0):
        raise ValueError("service requirements must be strictly positive for a lognormal fit")
    logs = np.log(svc)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))  # MLE of the lognormal scale

    return {
        "periods": PERIODS,
        "period_length": PERIOD_LENGTH,
        "lambda": [float(x) for x in lam],
        "arrival_counts": [int(x) for x in arrival_counts],
        "mu": mu,
        "sigma": sigma,
        "n_days": int(n_days),
        "n_service": int(svc.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
