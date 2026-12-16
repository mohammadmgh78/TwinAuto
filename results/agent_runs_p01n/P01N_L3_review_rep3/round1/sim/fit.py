"""Estimate the input models of the help desk from a history file.

Input models (see CLAUDE.md, System description, Input models):
  1. Arrivals: Poisson with piecewise-constant rate lambda_p per period p (customers/min).
     lambda_p = (arrivals in period p, all days, incl. balked) / (30 * number of days).
  2. Service: exponential with a single rate mu (per minute).
     mu = (number of service values, all periods and days) / (sum of those values).

Only the `arrivals` and `service` fields of history.jsonl are used.
"""
import json
import os
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), "history.jsonl")

    arrivals_per_period = [0] * N_PERIODS
    days = set()
    n_service = 0
    sum_service = 0.0

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f"period out of range: {p}")
            days.add(rec["day"])
            arrivals_per_period[p] += len(rec.get("arrivals") or [])
            for s in rec.get("service") or []:
                n_service += 1
                sum_service += float(s)

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in history")
    if n_service == 0 or sum_service <= 0.0:
        raise ValueError("no positive service values found in history")

    lam = [c / (PERIOD_MINUTES * n_days) for c in arrivals_per_period]
    mu = n_service / sum_service

    return {
        "lambda": lam,            # customers per minute, period 0..15
        "mu": mu,                 # service rate, per minute
        "n_days": n_days,
        "n_service_values": n_service,
        "n_arrivals_per_period": arrivals_per_period,
        "units": {"lambda": "customers/min", "mu": "1/min"},
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(f"wrote {out}")
