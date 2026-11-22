"""Fit the input models of the help-desk simulation.

Input models (from the System description):
  * Arrivals: Poisson process, one constant rate per half-hour period (16 rates),
    rate = arrivals counted in that period over all days / (n_days * 30 min).
    Balked arrivals are included.
  * Service: i.i.d. lognormal (no shift), fitted by maximum likelihood on all
    recorded service requirements: mu = mean(log s), sigma = sqrt(mean((log s - mu)^2)).
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _read_history(data_dir):
    rows = []
    with open(os.path.join(data_dir, "history.jsonl"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    rows = _read_history(data_dir)

    counts = np.zeros(N_PERIODS)
    exposure = np.zeros(N_PERIODS)  # observed minutes per period
    services = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        exposure[p] += PERIOD_LEN  # one observed period (a day may appear more than once under resampling)
        services.extend(float(s) for s in (r.get("service") or []))

    rates = [float(c / e) if e > 0 else 0.0 for c, e in zip(counts, exposure)]

    s = np.asarray(services, dtype=float)
    s = s[s > 0]
    if len(s) > 0:
        logs = np.log(s)
        mu = float(logs.mean())
        sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))
    else:
        mu, sigma = 0.0, 1.0
    if not np.isfinite(sigma) or sigma <= 0:
        sigma = 1e-6

    return {
        "arrival_rates": rates,          # per minute, index = period 0..15
        "service_lognormal": {"mu": mu, "sigma": sigma},
        "n_service_obs": int(len(s)),
        "n_period_obs": [int(e / PERIOD_LEN) for e in exposure],
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
