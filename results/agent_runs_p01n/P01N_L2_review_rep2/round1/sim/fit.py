"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (from the System description, *Input models*):
  1. Arrivals: piecewise-constant Poisson rate lambda_p per period p = 0..15,
     lambda_p = (arrivals in period p over all days, balked included) / (n_days * 30).
  2. Service requirements: exponential with rate mu,
     mu = (number of service requirements) / (sum of service requirements).
  3. Remaining service time: same exponential (no parameter of its own).
"""

import json
import os
import sys

PERIODS = 16
PERIOD_LENGTH = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), "history.jsonl")

    arrival_counts = [0] * PERIODS
    days = set()
    services = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec["day"])
            p = int(rec["period"])
            arrival_counts[p] += len(rec["arrivals"])
            services.extend(float(x) for x in rec["service"])

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in history file")

    lam = [arrival_counts[p] / (n_days * PERIOD_LENGTH) for p in range(PERIODS)]

    n_service = len(services)
    total_service = sum(services)
    if n_service == 0 or total_service <= 0:
        raise ValueError("no positive service requirements found in history file")
    mu = n_service / total_service

    return {
        "arrivals": {
            "family": "piecewise-constant Poisson",
            "lambda": lam,  # customers per minute, index = period 0..15
        },
        "service": {
            "family": "exponential",
            "mu": mu,  # per minute, same for both servers and all periods
        },
        "n_days": n_days,
        "n_arrivals_by_period": arrival_counts,
        "n_service": n_service,
        "period_length": PERIOD_LENGTH,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(params, fh, indent=2)
    print("wrote", out)
