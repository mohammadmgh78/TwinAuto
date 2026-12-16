"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (CLAUDE.md, System description, Input models):
  * Arrivals: Poisson process with piecewise-constant rate over the 16
    half-hour periods. rate[p] = (arrivals in period p over all recorded days)
    / (number of days * 30 minutes).
  * Service requirements: exponential with one rate for the whole day.
    rate = 1 / mean requirement over all customers who started service.
"""
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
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
    days = {int(r["day"]) for r in rows}
    n_days = len(days)
    if n_days == 0:
        raise ValueError("no recorded days in history.jsonl")

    arr_count = [0] * N_PERIODS
    n_service = 0
    service_sum = 0.0
    for r in rows:
        p = int(r["period"])
        arr_count[p] += len(r["arrivals"])
        for s in r["service"]:
            service_sum += float(s)
            n_service += 1

    arrival_rates = [arr_count[p] / (n_days * PERIOD_MINUTES) for p in range(N_PERIODS)]
    if n_service == 0 or service_sum <= 0.0:
        raise ValueError("no positive service requirements in history.jsonl")
    service_rate = n_service / service_sum  # = 1 / mean requirement (exponential MLE)

    return {
        "arrival_family": "poisson_piecewise_constant_16_periods",
        "service_family": "exponential",
        "n_days": n_days,
        "arrival_counts_per_period": arr_count,
        "n_service_customers": n_service,
        "arrival_rates": arrival_rates,   # arrivals per minute, index = period 0..15
        "service_rate": service_rate,     # per minute
        "service_mean": service_sum / n_service,
    }


if __name__ == "__main__":
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "..", "data")
    params = fit(data_dir)
    out = os.path.join(_HERE, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out)
    print("service_rate", params["service_rate"], "mean", params["service_mean"])
    print("arrival_rates", [round(x, 4) for x in params["arrival_rates"]])
