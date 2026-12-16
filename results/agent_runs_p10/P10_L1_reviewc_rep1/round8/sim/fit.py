"""Estimate the input models of the repair-shop simulator from a data folder.

Input models (see the System description, *Input models*):
  1. Arrivals: Poisson process, one rate per half-hour period (jobs per minute).
     Estimate: `arrive` rows of events.csv in period p / (number of days in
     events.csv * 30 min). Period = `period` column, or floor(time / 30) if
     events.csv has no period column.
  3. Repair (service) time: lognormal per job type k, exp(mu_k + sigma_k * Z).
     Estimate: maximum-likelihood mu_k, sigma_k from the log repair times of all
     repairs of type k (all technicians, all days). Repair time = depart time minus
     start time in events.csv (day clock: time + 30 * period if there is a period
     column, else time); jobs with no depart row are not used. The job type comes
     from the `type` column of the arrive rows if present, else from the arrivals
     in history.jsonl.
  2 and 4, 5: no parameters to fit.
"""
import csv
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


def _read_events(data_dir):
    path = os.path.join(data_dir, "events.csv")
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    events = _read_events(data_dir)

    # 1. Arrival rate per period (jobs per minute):
    #    `arrive` rows of events.csv in period p summed over all days / (number of days * 30 min).
    has_period = bool(events) and "period" in events[0]
    has_type = bool(events) and "type" in events[0]
    arr_count = np.zeros(N_PERIODS)
    n_days = len({int(e["day"]) for e in events})
    for e in events:
        if e["event"] == "arrive":
            if has_period:
                p = int(e["period"])
            else:
                # no period column: time is on the day clock
                p = int(float(e["time"]) // PERIOD_MIN)
            arr_count[p] += 1
    arrival_rate = []
    for p in range(N_PERIODS):
        if n_days > 0:
            arrival_rate.append(float(arr_count[p] / (n_days * PERIOD_MIN)))
        else:
            arrival_rate.append(0.0)

    # 3. Lognormal service time per type: MLE of mu and sigma of log(repair time).
    #    Repair time = depart time - start time of the job in events.csv, both on the
    #    day clock: time + 30 * period if events.csv has a period column, else time.
    #    Jobs without a depart row are not used.
    #    The job type is taken from the job's arrive row (`type` column if present,
    #    else the arrivals in history.jsonl), keyed by (day, id).
    job_type = {}
    if has_type:
        for e in events:
            if e["event"] == "arrive":
                job_type[(int(e["day"]), int(e["id"]))] = e["type"]
    else:
        # history.jsonl is opened only when events.csv has no type column
        rows = _read_history(data_dir)
        for r in rows:
            for a in r["arrivals"]:
                job_type[(int(r["day"]), int(a["id"]))] = a["type"]
    start_t, depart_t = {}, {}
    for e in events:
        if e["event"] not in ("start", "depart"):
            continue
        key = (int(e["day"]), int(e["id"]), int(e["server"]))
        clock = float(e["time"]) + (PERIOD_MIN * int(e["period"]) if has_period else 0.0)
        if e["event"] == "start":
            start_t[key] = clock
        else:
            depart_t[key] = clock
    logs = {k: [] for k in TYPES}
    for key, t0 in start_t.items():
        if key not in depart_t:
            continue
        k = job_type.get(key[:2])
        if k is None:
            raise ValueError(f"no arrival record for job {key[:2]} in {data_dir}")
        x = depart_t[key] - t0
        if x > 0.0:  # ln is defined only for positive repair times
            logs[k].append(np.log(x))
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
