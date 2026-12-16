"""Estimate the input models of the call-centre simulation.

Input models (System description, *Input models*):
  1. Premium calls: Poisson, one rate per period (16 periods), constant within a period.
  2. Standard calls: same family, own rate per period, independent.
  3. Service times: one lognormal, parameters on the log scale (mean and sd of log s),
     pooled over both types and all agents, no variation by period/type/agent.
  4. Remaining service: not fitted (uses item 3 at simulation time).

Only history.jsonl is used for the fit: arrivals and service requirements are
recorded inputs. events.csv is not used.
"""
import json
import math
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LENGTH = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    count_p = np.zeros(N_PERIODS)
    count_s = np.zeros(N_PERIODS)
    days_per_period = np.zeros(N_PERIODS)
    service_all = []

    for r in rows:
        p = int(r["period"])
        count_p[p] += len(r.get("arrivals_premium") or [])
        count_s[p] += len(r.get("arrivals_standard") or [])
        days_per_period[p] += 1
        service_all.extend(float(x) for x in (r.get("service") or []))

    # Poisson rate per period = arrivals / total observed minutes in that period.
    rate_p = [
        float(count_p[p] / (days_per_period[p] * PERIOD_LENGTH)) if days_per_period[p] > 0 else None
        for p in range(N_PERIODS)
    ]
    rate_s = [
        float(count_s[p] / (days_per_period[p] * PERIOD_LENGTH)) if days_per_period[p] > 0 else None
        for p in range(N_PERIODS)
    ]

    # Lognormal service times: maximum-likelihood estimates of the log-scale
    # mean and standard deviation (ddof=0).
    svc = np.asarray(service_all, dtype=float)
    svc = svc[svc > 0]
    if svc.size == 0:
        raise ValueError("no positive service times found in history.jsonl")
    logs = np.log(svc)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "premium_rate": rate_p,            # calls per minute, periods 0..15
        "standard_rate": rate_s,           # calls per minute, periods 0..15
        "service_mu": mu,                  # mean of log service time
        "service_sigma": sigma,            # sd of log service time
        "n_periods": N_PERIODS,
        "period_length": PERIOD_LENGTH,
        "n_days": int(max(days_per_period)) if len(rows) else 0,
        "n_service_samples": int(svc.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
