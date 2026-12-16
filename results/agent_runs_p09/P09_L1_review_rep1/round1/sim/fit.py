"""Estimate the help-desk input models from a data folder.

Input models (System description, "Input models"):
  * Arrivals: Poisson process, one constant rate (calls per minute) per period
    of the day (16 periods of 30 minutes). Rate of period p =
    (number of arrivals in period p on all days) / (number of days * 30).
  * Service times: one lognormal distribution S = exp(mu + sigma * Z) for all
    agents and periods. (mu, sigma) are the mean and the population standard
    deviation (maximum-likelihood estimates) of log(S), pooled over all calls
    of all agents, all days and all periods.

Only data_dir/history.jsonl is read. The event log is not used.
"""
import json
import math
import os

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _read_history(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    hist_path = os.path.join(os.fspath(data_dir), "history.jsonl")

    days = set()
    arrival_counts = [0] * N_PERIODS
    service = []
    for row in _read_history(hist_path):
        days.add(row["day"])
        p = int(row["period"])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f"period out of range: {p}")
        arrival_counts[p] += len(row["arrivals"])
        svc = row.get("service") or {}
        for key in ("1", "2", "3"):
            service.extend(float(x) for x in svc.get(key, []))

    n_days = len(days)
    if n_days == 0:
        raise ValueError(f"no periods found in {hist_path}")
    if not service:
        raise ValueError(f"no service times found in {hist_path}")

    rates = [arrival_counts[p] / (n_days * PERIOD_LEN) for p in range(N_PERIODS)]

    s = np.asarray(service, dtype=float)
    if np.any(s <= 0):
        raise ValueError("non-positive service time; lognormal fit undefined")
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))

    return {
        "arrival_rates": [float(r) for r in rates],
        "arrival_counts": [int(c) for c in arrival_counts],
        "n_days": int(n_days),
        "period_length": PERIOD_LEN,
        "service_mu": mu,
        "service_sigma": sigma,
        "n_service_calls": int(len(service)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
