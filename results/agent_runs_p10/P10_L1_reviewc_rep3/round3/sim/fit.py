"""Estimate the input models of the repair-shop simulator from a data folder.

Input models (see the System description, *Input models*):
  1. Arrivals: Poisson process, one rate per half-hour period (jobs per minute).
     Estimate: arrivals counted in period p / (number of days observed in p * 30 min).
  3. Repair (service) time: lognormal exp(mu + sigma * Z) per group: A, C (all
     technicians), B (Technician 2 only), B3 (type B by Technician 3 only).
     Estimate: maximum-likelihood mu, sigma of the log service times of each group,
     taken from the `starts` lists.
  2 and 4, 5: no parameters to fit.
"""
import json
import os
import sys

import numpy as np

TYPES = ("A", "B", "C")
SERVICE_KEYS = ("A", "B", "C", "B3")  # B3 = type B repaired by Technician 3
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

    # 1. Arrival rate per period (jobs per minute).
    arr_count = np.zeros(N_PERIODS)
    n_days = np.zeros(N_PERIODS)
    for r in rows:
        p = int(r["period"])
        arr_count[p] += len(r["arrivals"])
        n_days[p] += 1
    arrival_rate = []
    for p in range(N_PERIODS):
        if n_days[p] > 0:
            arrival_rate.append(float(arr_count[p] / (n_days[p] * PERIOD_MIN)))
        else:
            arrival_rate.append(0.0)

    # 3. Lognormal service time per group: MLE of mu and sigma of log(service).
    #    Groups: A, C (all technicians); B (Technician 2 only); B3 (Technician 3 only).
    logs = {k: [] for k in SERVICE_KEYS}
    for r in rows:
        for s in r["starts"]:
            x = float(s["service"])
            if x <= 0.0:
                continue
            srv = int(s["server"])
            if s["type"] == "B":
                if srv == 3:
                    logs["B3"].append(np.log(x))
                elif srv == 2:
                    logs["B"].append(np.log(x))
            else:
                logs[s["type"]].append(np.log(x))
    service = {}
    for k in SERVICE_KEYS:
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
