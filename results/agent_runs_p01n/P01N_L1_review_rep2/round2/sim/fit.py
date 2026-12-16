"""Estimate the input models of the help-desk simulator from history data.

Input models (from the System description, Input models 1-2):
  1. Arrivals: homogeneous Poisson process per period p (0..15). Rate per period
     = arrivals in period p over all days (balked ones included) / (days * 30).
  2. Service requirements: lognormal, same for both servers, all periods and days.
     mu, sigma = maximum likelihood estimates of mean and sd of log(service),
     pooled over periods.

Only the files in data_dir/history.jsonl are used (the recorded inputs).
"""

import json
import math
import os
import sys


N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    hist_path = os.path.join(os.fspath(data_dir), "history.jsonl")
    days = set()
    arrivals_count = [0] * N_PERIODS
    log_service = []

    with open(hist_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            days.add(rec["day"])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f"period out of range: {p}")
            arrivals_count[p] += len(rec.get("arrivals") or [])
            for s in rec.get("service") or []:
                s = float(s)
                if s <= 0:
                    raise ValueError(f"non-positive service requirement: {s}")
                log_service.append(math.log(s))

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in history")

    minutes_per_period = n_days * PERIOD_MINUTES
    rates = [arrivals_count[p] / minutes_per_period for p in range(N_PERIODS)]

    n = len(log_service)
    if n == 0:
        raise ValueError("no service requirements found in history")
    mu = sum(log_service) / n
    sigma = math.sqrt(sum((x - mu) ** 2 for x in log_service) / n)  # MLE (ddof=0)

    return {
        "model": {
            "arrivals": "poisson_per_period",
            "service": "lognormal_same_both_servers",
        },
        "n_days": n_days,
        "arrival_rate_per_min": rates,
        "arrival_counts": arrivals_count,
        "service_mu": mu,
        "service_sigma": sigma,
        "n_service_obs": n,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "params.json")
    params = fit(data_dir)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(params, fh, indent=2)
    print(json.dumps(params, indent=2))
