"""Parameter estimation for the help-desk simulation model.

Estimates the input models named in the System description:

1. Arrivals: one Poisson rate per half-hour period (per minute).
   lambda_p = (arrival times in period p over all days, incl. balkers)
              / (number of distinct days * 30 minutes)
2. Service requirements: lognormal(mu, sigma) for both servers and all periods,
   by maximum likelihood: mean and population std of log(service values).

Only data/history.jsonl is used (the arrival times and service requirements).
"""

import json
import math
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LENGTH = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    records = _read_history(data_dir)
    if not records:
        raise ValueError("history.jsonl contains no records")

    days = set()
    arrival_counts = [0] * N_PERIODS
    log_service = []
    for rec in records:
        p = int(rec["period"])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f"period out of range: {p}")
        days.add(rec["day"])
        arrival_counts[p] += len(rec.get("arrivals") or [])
        for s in rec.get("service") or []:
            s = float(s)
            if not s > 0:
                raise ValueError(f"non-positive service requirement: {s}")
            log_service.append(math.log(s))

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in history.jsonl")
    if not log_service:
        raise ValueError("no service requirements found in history.jsonl")

    rates = [arrival_counts[p] / (n_days * PERIOD_LENGTH) for p in range(N_PERIODS)]

    logs = np.asarray(log_service, dtype=float)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "model": "help_desk_v1",
        "n_days": int(n_days),
        "n_service_observations": int(logs.size),
        "arrival_rate_per_min": [float(r) for r in rates],
        "arrival_counts_by_period": [int(c) for c in arrival_counts],
        "service_lognormal_mu": mu,
        "service_lognormal_sigma": sigma,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "params.json")
    params = fit(data_dir)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
