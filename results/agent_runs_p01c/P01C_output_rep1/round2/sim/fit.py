"""Estimate the input models named in the System description.

- Arrivals: Poisson process, one constant rate per half-hour period (0-15),
  same for every day. MLE rate = (number of recorded arrivals in that period,
  including balkers, over all days) / (number of days observed * 30 min).
- Service: one lognormal (no shift), pooled over servers, periods and days.
  MLE: mu = mean(log s), sigma = sqrt(mean((log s - mu)^2)).
"""
import json
import os

import numpy as np

PERIOD_LEN = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    path = os.path.join(data_dir, "history.jsonl")
    counts = np.zeros(N_PERIODS)
    exposure = np.zeros(N_PERIODS)  # minutes observed per period
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            p = int(r["period"])
            counts[p] += len(r["arrivals"])
            exposure[p] += PERIOD_LEN
            services.extend(float(s) for s in r["service"])

    rates = [float(c / e) if e > 0 else 0.0 for c, e in zip(counts, exposure)]
    s = np.asarray(services, dtype=float)
    s = s[s > 0]
    logs = np.log(s)
    mu = float(np.mean(logs))
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))

    return {
        "arrival": {
            "family": "poisson_piecewise_constant",
            "rate_per_min": rates,
            "n_arrivals": [int(c) for c in counts],
            "minutes_observed": [float(e) for e in exposure],
        },
        "service": {
            "family": "lognormal",
            "mu": mu,
            "sigma": sigma,
            "n": int(len(s)),
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
