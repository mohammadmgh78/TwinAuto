"""Fit the input models of the help desk simulation.

Arrivals : Poisson process, one constant rate per half-hour period (0-15),
           rate = (arrivals in that period over all days, balks included)
                  / (number of days * 30 minutes).
Service  : i.i.d. lognormal, fitted by maximum likelihood to all recorded
           service requirements (mu, sigma of log service time, no shift).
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
    obs = np.zeros(N_PERIODS)  # number of observed (day, period) records
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            p = int(r["period"])
            counts[p] += len(r["arrivals"])
            obs[p] += 1
            services.extend(float(s) for s in r["service"])
    rates = np.where(obs > 0, counts / np.maximum(obs, 1) / PERIOD_LEN, 0.0)
    logs = np.log(np.asarray(services, dtype=float))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))  # MLE
    return {
        "arrival_rates": [float(x) for x in rates],  # per minute, per period
        "service_lognormal": {"mu": mu, "sigma": sigma},
        "capacity": 8,
        "s2_threshold": 3,  # round 3: 5 -> 4 (feedback round1) -> 3 (feedback round2): y2 still underpredicted, y1 overpredicted, logic share 0.83-0.88
        "n_service_obs": int(len(services)),
        "n_days_per_period": [int(x) for x in obs],
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
