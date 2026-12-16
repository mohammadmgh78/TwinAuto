"""Estimate the input models of the help desk simulator (CLAUDE.md, *Input models*).

Arrivals: one homogeneous Poisson rate lambda_p (customers per minute) per period p = 0..15,
          MLE = (number of arrivals in period p over all days) / (number of days * 30 minutes).
Service:  lognormal X = exp(mu + sigma Z), one (mu, sigma) for all periods and both servers,
          MLE from all service requirements: mu = mean(log x), sigma = sqrt(mean((log x - mu)^2)).
"""
import json
import math
import os

import numpy as np

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, "history.jsonl")
    n_arr = np.zeros(N_PERIODS)
    n_days = np.zeros(N_PERIODS)
    service_logs = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            n_arr[p] += len(rec["arrivals"])  # balking customers included
            n_days[p] += 1
            service_logs.extend(math.log(float(x)) for x in rec["service"])

    lam = []
    for p in range(N_PERIODS):
        exposure = n_days[p] * PERIOD_MINUTES
        lam.append(float(n_arr[p] / exposure) if exposure > 0 else 0.0)

    logs = np.asarray(service_logs, dtype=float)
    mu = float(logs.mean())
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))  # MLE (ddof = 0)

    return {
        "lambda": lam,
        "mu": mu,
        "sigma": sigma,
        "n_arrivals": [int(v) for v in n_arr],
        "n_days": [int(v) for v in n_days],
        "n_service": int(logs.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
