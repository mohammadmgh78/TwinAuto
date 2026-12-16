"""Fit the input models named in the System description (CLAUDE.md).

Arrivals: NHPP, piecewise-constant rate per 30-min period (16 rates), MLE =
          total arrivals in period (balks included) / (n_days_observed * 30).
Service:  lognormal (no shift), MLE: mu = mean(log S), sigma = std(log S) (ddof=0),
          on all `service` lists in history.jsonl.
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
    n_obs = np.zeros(N_PERIODS)  # number of (day, period) records observed
    services = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        n_obs[p] += 1
        services.extend(float(s) for s in (r.get("service") or []))

    rates = []
    for p in range(N_PERIODS):
        T = n_obs[p] * PERIOD_LEN
        rates.append(float(counts[p] / T) if T > 0 else 0.0)

    s = np.asarray(services, dtype=float)
    s = s[s > 0]
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))

    return {
        "period_length": PERIOD_LEN,
        "arrival": {
            "family": "nhpp_piecewise_constant",
            "rates_per_min": rates,
            "counts": [int(c) for c in counts],
            "n_days_per_period": [int(n) for n in n_obs],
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
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
