"""Estimate the input models of the help-desk simulator.

Arrivals: Poisson process, one constant rate per half-hour period (0-15),
    rate = arrivals in that period over all days / (number of days * 30 min).
    All recorded arrivals are used, including customers who balked.
Service: one lognormal (no shift) fitted by maximum likelihood to all recorded
    service requirements: mu = mean(log s), sigma = sd(log s) with ddof=0.
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _read_history(data_dir):
    rows = []
    with open(os.path.join(data_dir, "history.jsonl"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    rows = _read_history(data_dir)

    counts = np.zeros(N_PERIODS)
    days_per_period = [set() for _ in range(N_PERIODS)]
    services = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        days_per_period[p].add(r["day"])
        services.extend(float(s) for s in (r.get("service") or []))

    rates = []
    for p in range(N_PERIODS):
        exposure = len(days_per_period[p]) * PERIOD_LEN
        rates.append(float(counts[p] / exposure) if exposure > 0 else 0.0)

    s = np.asarray([x for x in services if x > 0], dtype=float)
    logs = np.log(s)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "arrival_rates": rates,          # per minute, index = period
        "service_lognorm": {"mu": mu, "sigma": sigma},
        "n_days": int(len({r["day"] for r in rows})),
        "n_service_obs": int(len(s)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
