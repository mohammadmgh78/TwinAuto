"""Fit the input models of the help-desk simulation.

Arrivals: piecewise-constant Poisson rate, one rate per half-hour period
          (count of all arrivals incl. balks in that period / (n_days * 30)).
Service:  one lognormal (no shift), fitted by maximum likelihood to all
          recorded service requirements.
"""
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    path = os.path.join(data_dir, "history.jsonl")
    counts = np.zeros(N_PERIODS)
    days_per_period = [set() for _ in range(N_PERIODS)]
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            p = int(r["period"])
            counts[p] += len(r["arrivals"])
            days_per_period[p].add(r["day"])
            services.extend(float(s) for s in r["service"])

    rates = []
    for p in range(N_PERIODS):
        n_obs = len(days_per_period[p])
        rates.append(float(counts[p] / (n_obs * PERIOD_LEN)) if n_obs else 0.0)

    logs = np.log(np.asarray(services, dtype=float))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))  # MLE

    return {
        "arrival_rates": rates,          # per minute, index = period 0..15
        "service_lognorm": {"mu": mu, "sigma": sigma},
        "n_service_obs": int(len(services)),
        "n_days": int(max(len(d) for d in days_per_period)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
