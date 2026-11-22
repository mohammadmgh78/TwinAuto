"""Estimate the input models of the help-desk simulation.

Input models (System description, *Input models*):
  * Arrivals: Poisson process, piecewise-constant rate per half-hour period
    (16 rates, same every day).  rate[p] = (#arrivals in period p over all days,
    including balked customers) / (#days observed for p * 30 min).
  * Service: i.i.d. lognormal (no shift), same for both servers, all periods.
    Fitted by maximum likelihood on all recorded service requirements:
    mu = mean(log s), sigma = sqrt(mean((log s - mu)^2)).
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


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
    exposure = np.zeros(N_PERIODS)  # observed minutes per period
    services = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        exposure[p] += PERIOD_LEN
        services.extend(float(s) for s in (r.get("service") or []))

    rates = [float(c / e) if e > 0 else 0.0 for c, e in zip(counts, exposure)]

    s = np.asarray([x for x in services if x > 0], dtype=float)
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))  # MLE (ddof=0)

    return {
        "arrival_rates": rates,  # per minute, index = period 0..15
        "period_length": PERIOD_LEN,
        "service": {"dist": "lognormal", "mu": mu, "sigma": sigma},
        "n_service_obs": int(len(s)),
        "arrival_counts": [int(c) for c in counts],
        "exposure_minutes": [float(e) for e in exposure],
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
