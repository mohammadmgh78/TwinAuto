"""Estimate the input models of the call-centre simulator.

Input models (CLAUDE.md, System description, Input models 1, 2, 4):
  * lambda_P[p], lambda_S[p] (p = 0..15): Poisson MLE per half-hour period,
    arrivals in period p over all days divided by (number of days * 30 min).
  * mu, sigma of the lognormal service requirement: MLE on ln(requirement),
    sigma with divisor n.

Only data_dir/history.jsonl is used.
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), "history.jsonl")
    days = set()
    n_arr_P = np.zeros(N_PERIODS)
    n_arr_S = np.zeros(N_PERIODS)
    services = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            days.add(rec["day"])
            n_arr_P[p] += len(rec.get("arrivals_premium") or [])
            n_arr_S[p] += len(rec.get("arrivals_standard") or [])
            services.extend(float(x) for x in (rec.get("service") or []))

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no periods found in " + path)
    if not services:
        raise ValueError("no service requirements found in " + path)

    exposure = n_days * PERIOD_MINUTES  # minutes of observation per period
    lam_P = n_arr_P / exposure
    lam_S = n_arr_S / exposure

    logs = np.log(np.asarray(services, dtype=float))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))  # divisor n, as specified

    return {
        "lambda_P": [float(x) for x in lam_P],  # calls per minute, per period
        "lambda_S": [float(x) for x in lam_S],
        "mu": mu,
        "sigma": sigma,
        "n_days": int(n_days),
        "n_service_requirements": int(len(services)),
        "time_unit": "minutes",
    }


if __name__ == "__main__":
    data = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "..", "data")
    params = fit(data)
    out = os.path.join(_HERE, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out)
