"""Fit the input models of the help-desk simulator.

Input models (from the System description):
- Arrivals: Poisson process, one constant rate per half-hour period (16 periods),
  rate_p = (arrivals in period p over all days, including balked) / (n_days_p * 30).
- Service: i.i.d. lognormal (no shift), fitted by maximum likelihood to all
  recorded service requirements: mu = mean(log s), sigma = sqrt(mean((log s - mu)^2)).
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    rows = []
    with open(os.path.join(data_dir, "history.jsonl"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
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

    s = np.asarray([x for x in services if x > 0], dtype=float)
    if len(s) >= 2:
        logs = np.log(s)
        mu = float(np.mean(logs))
        sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))  # MLE (ddof=0)
    else:
        mu, sigma = 0.0, 1.0

    return {
        "arrival_rates": rates,          # per minute, index = period 0..15
        "service_lognorm_mu": mu,        # mean of log service time
        "service_lognorm_sigma": sigma,  # sd of log service time (MLE)
        "n_service_obs": int(len(s)),
        "n_days_per_period": [int(x) for x in n_obs],
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
