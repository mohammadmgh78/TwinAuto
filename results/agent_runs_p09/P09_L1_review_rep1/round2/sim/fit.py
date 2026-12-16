"""Estimate the help-desk input models from a data folder.

Input models (System description, "Input models"):
  * Arrivals: Poisson process, one constant rate (calls per minute) per period
    of the day (16 periods of 30 minutes). Rate of period p =
    (number of arrivals in period p on all days) / (number of days * 30).
  * Service times, Agents 1 and 2: lognormal S = exp(mu12 + sigma12 * Z), one
    pair fitted to the service times of Agents 1 and 2 pooled.
  * Service times, Agent 3: lognormal S = exp(mu3 + sigma3 * Z), its own pair,
    fitted to the service times of Agent 3.
  Each (mu, sigma) is the maximum-likelihood estimate: mean and population
  standard deviation (ddof=0) of log(S).

Only data_dir/history.jsonl is read. The event log is not used.
"""
import json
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


def _lognormal_mle(values, name):
    s = np.asarray(values, dtype=float)
    if s.size == 0:
        raise ValueError(f"no service times for {name}")
    if np.any(s <= 0):
        raise ValueError(f"non-positive service time for {name}; lognormal fit undefined")
    logs = np.log(s)
    return float(logs.mean()), float(logs.std(ddof=0))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    hist_path = os.path.join(os.fspath(data_dir), "history.jsonl")

    days = set()
    arrival_counts = [0] * N_PERIODS
    svc12 = []
    svc3 = []
    for row in _read_history(hist_path):
        days.add(row["day"])
        p = int(row["period"])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f"period out of range: {p}")
        arrival_counts[p] += len(row["arrivals"])
        svc = row.get("service") or {}
        svc12.extend(float(x) for x in svc.get("1", []))
        svc12.extend(float(x) for x in svc.get("2", []))
        svc3.extend(float(x) for x in svc.get("3", []))

    n_days = len(days)
    if n_days == 0:
        raise ValueError(f"no periods found in {hist_path}")

    rates = [arrival_counts[p] / (n_days * PERIOD_LEN) for p in range(N_PERIODS)]
    mu12, sigma12 = _lognormal_mle(svc12, "Agents 1 and 2")
    mu3, sigma3 = _lognormal_mle(svc3, "Agent 3")

    return {
        "arrival_rates": [float(r) for r in rates],
        "arrival_counts": [int(c) for c in arrival_counts],
        "n_days": int(n_days),
        "period_length": PERIOD_LEN,
        "service_mu12": mu12,
        "service_sigma12": sigma12,
        "service_mu3": mu3,
        "service_sigma3": sigma3,
        "n_service_calls_12": int(len(svc12)),
        "n_service_calls_3": int(len(svc3)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
