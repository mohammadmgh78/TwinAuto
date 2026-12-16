"""Estimate the input models of the help-desk simulator from history data.

Input models (from the System description, *Input models*):
  * Arrivals: Poisson with one rate lambda_p per period index p (0-15), the
    maximum-likelihood rate  (arrivals incl. balked) / (30 min * history periods with index p).
  * Service requirements: exponential with a single rate mu per minute, the
    maximum-likelihood rate  (number of service values) / (sum of service values).

Usage:
    python sim/fit.py [data_dir]      # writes sim/params.json
"""

import json
import os
import sys
from pathlib import Path

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    history = Path(data_dir) / "history.jsonl"

    n_periods = [0] * N_PERIODS      # history periods with each index
    n_arrivals = [0] * N_PERIODS     # arrivals (balked included) per index
    n_service = 0                    # number of service values
    sum_service = 0.0                # sum of service values (minutes)

    with open(history, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f"period index out of range: {p}")
            n_periods[p] += 1
            n_arrivals[p] += len(rec.get("arrivals") or [])
            for s in rec.get("service") or []:
                n_service += 1
                sum_service += float(s)

    # Poisson MLE per period index; None if the index never occurs in the data.
    arrival_rates = [
        (n_arrivals[p] / (PERIOD_MINUTES * n_periods[p])) if n_periods[p] > 0 else None
        for p in range(N_PERIODS)
    ]
    # Exponential MLE of the service rate; None if no service values.
    service_rate = (n_service / sum_service) if sum_service > 0 else None

    return {
        "arrival_rates": arrival_rates,          # lambda_p, arrivals per minute, p = 0..15
        "service_rate": service_rate,            # mu, per minute
        "period_minutes": PERIOD_MINUTES,
        "history_periods_per_index": n_periods,  # for transparency of the estimates
        "arrivals_per_index": n_arrivals,
        "service_count": n_service,
        "service_total_minutes": sum_service,
    }


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    data_dir = sys.argv[1] if len(sys.argv) > 1 else str(here.parent / "data")
    params = fit(data_dir)
    out = os.path.join(str(here), "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps({k: params[k] for k in ("arrival_rates", "service_rate")}, indent=2))
    print("wrote", out)
