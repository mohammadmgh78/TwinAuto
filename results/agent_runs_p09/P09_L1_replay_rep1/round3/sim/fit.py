"""Estimate the help-desk input models from a history folder.

Input models (CLAUDE.md, System description, *Input models*):
  * Arrivals: Poisson with a constant rate lambda_p (callers per minute) in each
    of the 16 periods. Estimated as (number of arrivals in period p over all
    days) / (number of days observed x 30 minutes). Only the `arrivals` fields
    of history.jsonl are used.
  * Service requirements: lognormal with a common sigma; mu_12 for Agents 1 and 2
    (one common mean) and mu_3 for Agent 3. Estimated by maximum likelihood on
    the log service times of the calls each agent started (`service` fields of
    history.jsonl). Same parameters in all periods.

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
      service_sigma : common std of log(service time)
      service_mu_12, service_mu_3 : mean of log(service time) for Agents 1-2 and Agent 3
      plus a few counts used for the estimates.
    """
    rows = _read_history(data_dir)

    arrivals_per_period = np.zeros(PERIODS)
    rows_per_period = np.zeros(PERIODS)
    log_by_agent = {"1": [], "2": [], "3": []}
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
                    log_by_agent[key].append(math.log(s))

    # Arrival rate per period: arrivals / exposure minutes (rows x 30).
    rates = []
    for p in range(PERIODS):
        exposure = rows_per_period[p] * PERIOD_LEN
        rates.append(float(arrivals_per_period[p] / exposure) if exposure > 0 else 0.0)

    # Lognormal MLE, shared sigma, agent-specific means:
    #   mu_12 = mean of log S over calls started by Agents 1 and 2,
    #   mu_3  = mean of log S over calls started by Agent 3,
    #   sigma = sqrt of the pooled within-group mean squared deviation.
    log_12 = np.asarray(log_by_agent["1"] + log_by_agent["2"], dtype=float)
    log_3 = np.asarray(log_by_agent["3"], dtype=float)
    if len(log_12) == 0 or len(log_3) == 0:
        raise ValueError("need service times for Agents 1/2 and for Agent 3")
    mu_12 = float(np.mean(log_12))
    mu_3 = float(np.mean(log_3))
    ss = float(np.sum((log_12 - mu_12) ** 2) + np.sum((log_3 - mu_3) ** 2))
    sigma = math.sqrt(ss / (len(log_12) + len(log_3)))

    return {
        "arrival_rate": rates,
        "service_sigma": sigma,
        "service_mu_12": mu_12,
        "service_mu_3": mu_3,
        "n_days": len(days),
        "n_arrivals": int(arrivals_per_period.sum()),
        "n_service_12": int(len(log_12)),
        "n_service_3": int(len(log_3)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
