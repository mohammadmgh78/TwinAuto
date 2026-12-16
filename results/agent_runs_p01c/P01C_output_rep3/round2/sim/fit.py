"""Fit the input models named in the System description (CLAUDE.md).

- Arrivals: piecewise-constant NHPP, one rate per half-hour period p:
  lambda_p = (total arrivals in period p over all days, incl. balks) / (n_days_p * 30)
- Service: lognormal (no shift), MLE: mu = mean(log s), sigma = std(log s, ddof=0)
"""
import json
import os
import sys

import numpy as np

PERIOD_LEN = 30.0
N_PERIODS = 16


def _load_history(data_dir):
    rows = []
    with open(os.path.join(data_dir, "history.jsonl"), "r") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    rows = _load_history(data_dir)

    counts = np.zeros(N_PERIODS)
    n_obs = np.zeros(N_PERIODS)
    services = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        n_obs[p] += 1
        services.extend(float(s) for s in (r.get("service") or []))

    rates = []
    for p in range(N_PERIODS):
        rates.append(float(counts[p] / (n_obs[p] * PERIOD_LEN)) if n_obs[p] > 0 else 0.0)

    logs = np.log(np.asarray(services, dtype=float))
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "period_length": PERIOD_LEN,
        "arrival_rates": rates,          # per minute, index = period 0..15
        "arrival_counts": counts.tolist(),
        "arrival_obs_periods": n_obs.tolist(),
        "service": {"family": "lognormal", "mu": mu, "sigma": sigma,
                    "n": int(len(services))},
        "capacity": 8,
        "s2_threshold": 4,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
