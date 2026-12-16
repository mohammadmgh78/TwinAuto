"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (System description, *Input models*):
  * Arrivals: piecewise-constant Poisson rate lambda_p per period p = 0..15,
    lambda_p = (total arrivals in period p over all days) / (number of days * 30).
  * Service requirements: lognormal, ln S ~ Normal(mu, sigma^2), fitted by MLE
    on all service requirements (sigma with divisor n).

Only the `arrivals` and `service` fields of history.jsonl are used.
"""

import json
import math
import os
import sys

N_PERIODS = 16
PERIOD_LENGTH = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), "history.jsonl")

    days = set()
    arrival_counts = [0] * N_PERIODS
    service_values = []

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec["day"])
            p = int(rec["period"])
            arrival_counts[p] += len(rec.get("arrivals") or [])
            service_values.extend(float(x) for x in (rec.get("service") or []))

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in " + path)

    arrival_rates = [arrival_counts[p] / (n_days * PERIOD_LENGTH) for p in range(N_PERIODS)]

    if not service_values:
        raise ValueError("no service requirements found in " + path)
    if any(x <= 0 for x in service_values):
        raise ValueError("non-positive service requirement found in " + path)

    logs = [math.log(x) for x in service_values]
    n = len(logs)
    mu = sum(logs) / n
    sigma = math.sqrt(sum((v - mu) ** 2 for v in logs) / n)  # MLE: divisor n

    return {
        "arrival_rates": arrival_rates,          # customers per minute, index = period
        "arrival_counts": arrival_counts,        # total arrivals per period (information)
        "n_days": n_days,
        "service_mu": mu,                        # mean of ln(service)
        "service_sigma": sigma,                  # sd of ln(service), divisor n
        "n_services": n,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out_path = os.path.join(here, "params.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out_path)
    print(json.dumps(params, indent=2))
