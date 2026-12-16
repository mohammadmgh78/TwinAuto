"""Fit the input models named in the System description (CLAUDE.md).

1. Arrivals: piecewise-constant Poisson rate, one per half-hour period (16 rates).
   rate[p] = (# arrivals recorded in period p, incl. balked) / (# days with period p * 30 min).
2. Service requirements: two-parameter lognormal (no shift), MLE on all recorded
   service requirements: mu = mean(log s), sigma = sqrt(mean((log s - mu)^2)).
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
    ndays = np.zeros(N_PERIODS)
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            counts[p] += len(rec.get("arrivals") or [])
            ndays[p] += 1
            services.extend(float(s) for s in (rec.get("service") or []))

    rates = [float(c / (n * PERIOD_LEN)) if n > 0 else 0.0 for c, n in zip(counts, ndays)]

    s = np.asarray(services, dtype=float)
    s = s[s > 0]  # log of 0 undefined; lognormal has support (0, inf)
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))

    return {
        "period_length": PERIOD_LEN,
        "arrival_rates": rates,          # per minute, index = period 0..15
        "arrival_counts": [int(c) for c in counts],
        "days_per_period": [int(n) for n in ndays],
        "service_lognormal": {"mu": mu, "sigma": sigma, "n": int(len(s))},
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
