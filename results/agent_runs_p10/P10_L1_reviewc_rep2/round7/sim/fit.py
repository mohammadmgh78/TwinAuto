"""Estimate the input models of the repair-shop simulator from a data folder.

Input models (see the System description, *Input models*):
  1. Arrivals: Poisson process, one rate per half-hour period (jobs per minute).
     Estimate: arrivals in period p summed over all days / (number of days * 30 min),
     arrival counts from the `arrive` events of events.csv.
  3. Repair (service) time: lognormal per service class c, exp(mu_c + sigma_c * Z).
     Classes: A, B (type B by Technician 2), C, B3 (type B by Technician 3).
     Estimate: maximum-likelihood mu_c, sigma_c from the log service times of all
     repairs in class c (all days). Completed repairs: depart minus start in
     events.csv; repairs in progress at day end: `service` in history.jsonl starts.
  2. Job type: categorical, p_k = arrivals of type k over all days / all arrivals.
  4, 5: no parameters to fit.
"""
import csv
import json
import os
import sys

import numpy as np

TYPES = ("A", "B", "C")
CLASSES = ("A", "B", "C", "B3")
N_PERIODS = 16
PERIOD_MIN = 30.0


def _service_class(job_type, server):
    """Service class of a repair: type B done by Technician 3 is class B3."""
    if job_type == "B" and int(server) == 3:
        return "B3"
    return job_type


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _read_events(data_dir):
    path = os.path.join(data_dir, "events.csv")
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)
    events = _read_events(data_dir)

    # 1. Arrival rate per period (jobs per minute), counts from the arrive events of events.csv.
    arr_count = np.zeros(N_PERIODS)
    for e in events:
        if e["event"].strip() == "arrive":
            arr_count[int(e["period"])] += 1
    n_days = len({r["day"] for r in rows})
    arrival_rate = []
    for p in range(N_PERIODS):
        if n_days > 0:
            arrival_rate.append(float(arr_count[p] / (n_days * PERIOD_MIN)))
        else:
            arrival_rate.append(0.0)

    # 2. Job type probabilities: share of arrivals of each type over all days.
    type_count = {k: 0 for k in TYPES}
    for r in rows:
        for a in r["arrivals"]:
            type_count[a["type"]] += 1
    n_arr = sum(type_count.values())
    if n_arr == 0:
        raise ValueError(f"no arrivals in {data_dir}")
    type_probs = {k: float(type_count[k] / n_arr) for k in TYPES}

    # 3. Lognormal service time per service class: MLE of mu and sigma of log(service).
    # Completed repairs: depart minus start in events.csv (day time). Repairs still in
    # progress at day end (no depart event): service from history.jsonl starts.
    ev_start = {}
    ev_depart = {}
    for e in events:
        if e["event"].strip() in ("start", "depart"):
            key = (int(e["day"]), int(e["id"]), int(e["server"]))
            t_day = PERIOD_MIN * int(e["period"]) + float(e["time"])
            if e["event"].strip() == "start":
                ev_start[key] = t_day
            else:
                ev_depart[key] = t_day
    logs = {c: [] for c in CLASSES}
    for r in rows:
        day = int(r["day"])
        for s in r["starts"]:
            key = (day, int(s["id"]), int(s["server"]))
            if key in ev_depart and key in ev_start:
                x = ev_depart[key] - ev_start[key]
            else:
                x = float(s["service"])
            if x > 0.0:
                logs[_service_class(s["type"], s["server"])].append(np.log(x))
    service = {}
    for c in CLASSES:
        y = np.asarray(logs[c], dtype=float)
        if y.size == 0:
            raise ValueError(f"no repairs in service class {c} in {data_dir}")
        service[c] = {"n": int(y.size), "mu": float(y.mean()), "sigma": float(y.std())}

    return {
        "period_minutes": PERIOD_MIN,
        "arrival_rate": arrival_rate,  # index = period 0..15, jobs per minute
        "type_probs": type_probs,      # per type: p_A, p_B, p_C
        "service": service,            # per service class A, B, C, B3: n, lognormal mu, sigma
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
