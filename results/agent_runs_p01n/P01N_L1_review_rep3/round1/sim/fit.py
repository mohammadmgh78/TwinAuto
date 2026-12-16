"""Estimate the help-desk input models from history files (CLAUDE.md, System description, Input models).

Models fitted:
  * arrivals: piecewise-constant Poisson rate per period p (arrivals per minute), MLE =
    total arrivals in period p / (30 * number of days in the data);
  * service: lognormal, ln S ~ Normal(mu, sigma^2), MLE from ln of every service requirement
    in the `service` fields of the history lines.

Only history.jsonl is read; events.csv is not used.
"""

import json
import math
import os
import sys

N_PERIODS = 16
PERIOD_LEN = 30.0


def _read_history(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    hist = _read_history(os.path.join(str(data_dir), "history.jsonl"))
    if not hist:
        raise ValueError("history.jsonl contains no lines")

    days = {int(r["day"]) for r in hist}
    n_days = len(days)

    arrival_counts = [0] * N_PERIODS
    services = []
    for r in hist:
        p = int(r["period"])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f"period out of range: {p}")
        arrival_counts[p] += len(r.get("arrivals") or [])
        services.extend(float(s) for s in (r.get("service") or []))

    arrival_rates = [c / (PERIOD_LEN * n_days) for c in arrival_counts]

    if not services:
        raise ValueError("no service requirements found in history")
    if any(s <= 0 for s in services):
        raise ValueError("non-positive service requirement found")
    logs = [math.log(s) for s in services]
    n = len(logs)
    mu = sum(logs) / n
    sigma = math.sqrt(sum((x - mu) ** 2 for x in logs) / n)  # MLE (divide by n)

    return {
        "arrival_rates": arrival_rates,  # per minute, index = period 0..15
        "service_mu": mu,
        "service_sigma": sigma,
        "n_days": n_days,
        "n_arrivals_by_period": arrival_counts,
        "n_service_obs": n,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out_path = os.path.join(here, "params.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(params, fh, indent=2)
    print(json.dumps(params, indent=2))
