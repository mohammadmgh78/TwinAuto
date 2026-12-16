"""Estimate the input models of the call-centre simulator from history.jsonl.

Input models (from the System description, Input models 1 and 2):
  * Premium and Standard arrivals: independent Poisson processes, piecewise
    constant over the 16 half-hour periods. MLE rate for type X in period k is
    (number of type-X arrivals in period k over all days) / (number of days * 30).
  * Service requirements: exponential with one common rate mu.
    MLE is 1 / (mean of all service requirements over all periods and days).

Only history.jsonl is used (arrival times and service requirements, which are
recorded inputs). events.csv is not read.
"""

import json
import os
import sys

import numpy as np

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, "history.jsonl")

    n_arr_p = np.zeros(N_PERIODS)
    n_arr_s = np.zeros(N_PERIODS)
    days = set()
    service_sum = 0.0
    service_count = 0

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            k = int(rec["period"])
            days.add(rec["day"])
            n_arr_p[k] += len(rec["arrivals_premium"])
            n_arr_s[k] += len(rec["arrivals_standard"])
            for s in rec["service"]:
                service_sum += float(s)
                service_count += 1

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no periods found in %s" % path)
    if service_count == 0 or service_sum <= 0:
        raise ValueError("no positive service requirements found in %s" % path)

    observation_time = n_days * PERIOD_MINUTES  # minutes per period, summed over days
    rate_p = n_arr_p / observation_time
    rate_s = n_arr_s / observation_time
    mu = service_count / service_sum  # 1 / mean service requirement

    return {
        "period_minutes": PERIOD_MINUTES,
        "n_periods": N_PERIODS,
        "n_days": int(n_days),
        "rate_P": [float(x) for x in rate_p],   # arrivals per minute, period k = index
        "rate_S": [float(x) for x in rate_s],
        "mu": float(mu),                        # service rate per minute
        "n_service": int(service_count),
    }


def _main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out)
    print(json.dumps({k: v for k, v in params.items() if k not in ("rate_P", "rate_S")}, indent=2))


if __name__ == "__main__":
    _main(sys.argv)
