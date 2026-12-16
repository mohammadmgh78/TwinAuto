"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (CLAUDE.md, System description, "Input models" 1 and 2):
  1. Arrivals: Poisson process with rate lambda_p (per minute) for each
     half-hour period p = 0..15, constant within the period and the same on
     every day. Estimate: lambda_p = (arrivals in period p over all days,
     counting balking customers) / (number of days * 30).
  2. Service requirements: lognormal, S = exp(mu + sigma Z), one (mu, sigma)
     for both servers. MLE from all `service` values of all records:
     mu = mean(log S), sigma = std(log S) with divisor n.

Usage:
    python sim/fit.py [data_dir] [out_json]
Defaults: data_dir = ../data (relative to this file), out_json = sim/params.json.
"""

import json
import math
import os
import sys

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    records = []
    with open(path, encoding="utf-8") as f:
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

    days = {int(r["day"]) for r in records}
    n_days = len(days)

    arrival_counts = [0] * N_PERIODS
    log_services = []
    n_arrivals_total = 0
    for r in records:
        p = int(r["period"])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f"period out of range: {p}")
        n_here = len(r["arrivals"])
        arrival_counts[p] += n_here
        n_arrivals_total += n_here
        for s in r["service"]:
            s = float(s)
            if s <= 0.0:
                raise ValueError(f"non-positive service requirement: {s}")
            log_services.append(math.log(s))

    # Input model 1: lambda_p per minute.
    lam = [c / (n_days * PERIOD_MINUTES) for c in arrival_counts]

    # Input model 2: lognormal MLE (divisor n).
    n = len(log_services)
    if n == 0:
        raise ValueError("no service requirements in data")
    mu = sum(log_services) / n
    sigma = math.sqrt(sum((x - mu) ** 2 for x in log_services) / n)

    return {
        "lambda_per_min": [float(x) for x in lam],
        "mu": float(mu),
        "sigma": float(sigma),
        "n_days": int(n_days),
        "n_periods": N_PERIODS,
        "period_minutes": PERIOD_MINUTES,
        "n_arrivals": int(n_arrivals_total),
        "n_service": int(n),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "params.json")
    params = fit(data_dir)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
