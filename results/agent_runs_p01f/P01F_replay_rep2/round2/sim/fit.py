"""Fit the input models of the help-desk simulation.

Arrivals: Poisson, one constant rate per half-hour period (16 periods),
          rate = arrivals in that period over all days / (n_days * 30).
Service:  lognormal (no shift), MLE on all recorded service requirements.
"""
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    counts = np.zeros(N_PERIODS)
    days = [set() for _ in range(N_PERIODS)]
    services = []
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            counts[p] += len(rec["arrivals"])
            days[p].add(rec["day"])
            services.extend(float(s) for s in rec["service"])

    rates = []
    for p in range(N_PERIODS):
        n_days = len(days[p])
        rates.append(float(counts[p] / (n_days * PERIOD_LEN)) if n_days else 0.0)

    s = np.asarray(services, dtype=float)
    s = s[s > 0]
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))  # MLE

    return {
        "arrival_rates": rates,          # per minute, index = period
        "service_lognorm": {"mu": mu, "sigma": sigma},
        "capacity": 8,
        "s2_threshold": 3,  # corrected from 5 per feedback/round1.md (L4 table)
        "n_service_obs": int(len(s)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
