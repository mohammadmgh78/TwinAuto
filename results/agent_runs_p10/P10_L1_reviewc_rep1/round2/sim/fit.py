"""Estimate the input models of the repair-shop simulator from a data folder.

Input models (see the System description, *Input models*):
  1. Arrivals: Poisson process, one rate per half-hour period (jobs per minute).
     Estimate: arrivals counted in period p / (number of days observed in p * 30 min).
  3. Repair (service) time: lognormal per job type k, exp(mu_k + sigma_k * Z).
     Estimate: maximum-likelihood mu_k, sigma_k from the log service times of all
     repairs of type k (all technicians, all days), taken from the `starts` lists.
  2 and 4, 5: no parameters to fit.
"""
import json
import os
import sys

import numpy as np

TYPES = ("A", "B", "C")
N_PERIODS = 16
PERIOD_MIN = 30.0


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
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    # 1. Arrival rate per period (jobs per minute):
    #    arrivals in period p summed over all days / (number of days * 30 min).
    arr_count = np.zeros(N_PERIODS)
    n_days = len({r["day"] for r in rows})
    for r in rows:
        p = int(r["period"])
        arr_count[p] += len(r["arrivals"])
    arrival_rate = []
    for p in range(N_PERIODS):
        if n_days > 0:
            arrival_rate.append(float(arr_count[p] / (n_days * PERIOD_MIN)))
        else:
            arrival_rate.append(0.0)

    # 3. Lognormal service time per type: MLE of mu and sigma of log(service),
    #    using the `service` value of every start in `starts` that has one.
    logs = {k: [] for k in TYPES}
    for r in rows:
        for s in r["starts"]:
            if s.get("service") is None:
                continue
            x = float(s["service"])
            if x > 0.0:  # ln is defined only for positive service times
                logs[s["type"]].append(np.log(x))
    service = {}
    for k in TYPES:
        y = np.asarray(logs[k], dtype=float)
        if y.size == 0:
            raise ValueError(f"no repairs of type {k} in {data_dir}")
        service[k] = {"mu": float(y.mean()), "sigma": float(y.std())}

    return {
        "period_minutes": PERIOD_MIN,
        "arrival_rate": arrival_rate,  # index = period 0..15, jobs per minute
        "service": service,            # per type: lognormal mu, sigma
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
