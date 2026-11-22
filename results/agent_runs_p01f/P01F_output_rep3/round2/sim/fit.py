"""Estimate the input models of the help-desk simulator.

Input models (as given in the System description):
  * Arrivals: Poisson process, one constant rate per half-hour period (16 rates),
    rate_p = (arrivals in period p over all days, balked included) / (n_days_p * 30).
  * Service: i.i.d. lognormal (no shift), fitted by maximum likelihood to all
    recorded service requirements: mu = mean(log s), sigma = std(log s) (ddof=0).
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    path = os.path.join(data_dir, "history.jsonl")
    counts = np.zeros(N_PERIODS)
    n_obs = np.zeros(N_PERIODS)
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            counts[p] += len(rec.get("arrivals") or [])
            n_obs[p] += 1
            services.extend(float(s) for s in (rec.get("service") or []))

    rates = []
    for p in range(N_PERIODS):
        rates.append(float(counts[p] / (n_obs[p] * PERIOD_LEN)) if n_obs[p] > 0 else 0.0)

    s = np.asarray(services, dtype=float)
    s = s[s > 0]
    logs = np.log(s)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs))  # MLE (ddof=0)

    return {
        "arrival_rate": rates,  # per minute, indexed by period 0..15
        "service_lognorm": {"mu": mu, "sigma": sigma},
        "n_service_obs": int(len(s)),
        "period_length": PERIOD_LEN,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
