"""Estimate the help-desk input models from a history folder.

Input models (CLAUDE.md, System description, *Input models*):
  * Arrivals: Poisson with a constant rate lambda_p (callers per minute) in each
    of the 16 periods. Estimated as (number of arrivals in period p over all
    days) / (number of days observed x 30 minutes). Only the `arrivals` fields
    of history.jsonl are used.
  * Service requirements: one lognormal distribution for all agents and periods.
    Estimated by maximum likelihood on the log service times: mu = mean(log S),
    sigma = sqrt(mean((log S - mu)^2)). Only the `service` fields of
    history.jsonl are used (every service requirement of a call that started in
    the period, for agents 1, 2 and 3).

Usage:
    python fit.py [data_dir]
Writes params.json next to this file.
"""

import json
import math
import os
import sys

import numpy as np

PERIODS = 16
PERIOD_LEN = 30.0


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

    Return a JSON-serializable dict of parameters:
      arrival_rate : list of 16 floats, lambda_p in callers per minute
      service_mu, service_sigma : mean and std of log(service time)
      plus a few counts used for the estimates.
    """
    rows = _read_history(data_dir)

    arrivals_per_period = np.zeros(PERIODS)
    rows_per_period = np.zeros(PERIODS)
    log_service = []
    days = set()

    for r in rows:
        p = int(r["period"])
        days.add(int(r["day"]))
        rows_per_period[p] += 1
        arrivals_per_period[p] += len(r.get("arrivals", []))
        service = r.get("service", {}) or {}
        for key in ("1", "2", "3"):
            for s in service.get(key, []) or []:
                s = float(s)
                if s > 0:
                    log_service.append(math.log(s))

    # Arrival rate per period: arrivals / exposure minutes (rows x 30).
    rates = []
    for p in range(PERIODS):
        exposure = rows_per_period[p] * PERIOD_LEN
        rates.append(float(arrivals_per_period[p] / exposure) if exposure > 0 else 0.0)

    # Lognormal MLE on log service times.
    if len(log_service) == 0:
        raise ValueError("no service times found in history.jsonl")
    logs = np.asarray(log_service, dtype=float)
    mu = float(np.mean(logs))
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))

    return {
        "arrival_rate": rates,
        "service_mu": mu,
        "service_sigma": sigma,
        "n_days": len(days),
        "n_arrivals": int(arrivals_per_period.sum()),
        "n_service": int(len(log_service)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
