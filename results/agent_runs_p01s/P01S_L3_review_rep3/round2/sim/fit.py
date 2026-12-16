"""Parameter estimation for the help-desk simulation.

Input models (from the System description, *Input models*):
  1. Arrivals: Poisson process with one piecewise-constant rate per
     half-hour period p = 0..15. MLE rate = (arrivals in period p, all days,
     balks included) / (number of days observed in period p * 30 minutes).
  2. Service requirements: lognormal, S = exp(mu + sigma * Z).
     MLE: mu and sigma are the mean and (population) standard deviation of the
     logarithms of all recorded service requirements, pooled over periods and days.

Only data_dir/history.jsonl is read. events.csv is not used.
"""
import json
import math
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0
HISTORY_FILE = "history.jsonl"


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), HISTORY_FILE)

    arrival_counts = np.zeros(N_PERIODS, dtype=float)
    period_records = np.zeros(N_PERIODS, dtype=int)
    service_logs = []

    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f"period out of range: {p}")
            period_records[p] += 1
            arrival_counts[p] += len(rec["arrivals"])
            for s in rec["service"]:
                service_logs.append(math.log(float(s)))

    if np.any(period_records == 0):
        missing = [int(p) for p in np.flatnonzero(period_records == 0)]
        raise ValueError(f"no records for periods {missing}")

    # Poisson MLE per period: rate = count / exposure (minutes).
    exposure = period_records * PERIOD_MINUTES
    arrival_rate = arrival_counts / exposure

    # Lognormal MLE on the log-service times.
    logs = np.asarray(service_logs, dtype=float)
    if logs.size == 0:
        raise ValueError("no service requirements in history")
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "periods": N_PERIODS,
        "period_minutes": PERIOD_MINUTES,
        "arrival_rate": [float(r) for r in arrival_rate],  # customers per minute
        "arrival_count": [float(c) for c in arrival_counts],
        "days_per_period": [int(n) for n in period_records],
        "service": {
            "family": "lognormal",
            "mu": mu,
            "sigma": sigma,
            "n_obs": int(logs.size),
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(f"wrote {out}")
