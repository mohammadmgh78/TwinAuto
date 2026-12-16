"""Estimate the input models of the call-centre simulator.

Input models (from the System description, 'Input models'):
  1. Arrivals: for each type (P, S) and each of the 16 half-hour periods, a
     constant Poisson rate per minute, fitted by maximum likelihood:
     count of arrivals of that type in the period, summed over all days,
     divided by the observed minutes in that period (30 per day).
  2. Service times: lognormal(mu, sigma), fitted by maximum likelihood on the
     logs of all recorded service requirements (both types, all agents, all
     periods): mu = mean(log S), sigma = std(log S) with divisor n (MLE).
"""

import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    days = sorted({int(r["day"]) for r in rows})
    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in history.jsonl")

    counts = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    service = []
    for r in rows:
        p = int(r["period"])
        counts["P"][p] += len(r.get("arrivals_premium") or [])
        counts["S"][p] += len(r.get("arrivals_standard") or [])
        service.extend(float(s) for s in (r.get("service") or []))

    # Observed minutes per period: 30 minutes per day, over all days.
    minutes_per_period = PERIOD_MINUTES * n_days
    rates = {
        cls: [float(counts[cls][p] / minutes_per_period) for p in range(N_PERIODS)]
        for cls in ("P", "S")
    }

    service = np.asarray(service, dtype=float)
    if service.size == 0 or np.any(service <= 0):
        raise ValueError("service requirements must be non-empty and positive")
    logs = np.log(service)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "arrival_rate": rates,  # rate per minute, rates[cls][period]
        "arrival_rate_units": "per minute",
        "service": {"family": "lognormal", "mu": mu, "sigma": sigma},
        "n_days": n_days,
        "n_service_records": int(service.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
