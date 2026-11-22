"""Fit the input models of the help-desk simulation.

Arrivals: piecewise-constant Poisson rate, one per half-hour period (0-15),
          rate = arrivals in that period over all days / (n_days * 30 min),
          counting balked arrivals too.
Service:  one lognormal (no shift), fitted by maximum likelihood to all
          recorded service requirements.
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    rows = []
    with open(os.path.join(data_dir, "history.jsonl")) as f:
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
        services.extend(float(s) for s in (r.get("service") or []) if s is not None and s > 0)

    rates = []
    for p in range(N_PERIODS):
        rates.append(float(counts[p] / (n_obs[p] * PERIOD_LEN)) if n_obs[p] > 0 else 0.0)

    logs = np.log(np.asarray(services, dtype=float))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))  # MLE

    return {
        "arrival_rate": rates,                # per minute, index = period
        "service_lognorm": {"mu": mu, "sigma": sigma},
        "n_service_obs": int(len(services)),
        "n_days_per_period": [int(x) for x in n_obs],
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
