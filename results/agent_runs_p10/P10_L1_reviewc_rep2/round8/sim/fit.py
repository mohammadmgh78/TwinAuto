"""Estimate the input models of the repair-shop simulator from a data folder.

Input models (see the System description, *Input models*):
  1. Arrivals: Poisson process, one rate per half-hour period (jobs per minute).
     Estimate: arrivals in period p summed over all days / (number of days * 30 min),
     arrival counts from the `arrive` events of events.csv (period = integer part of
     time from the day start / 30); number of days = distinct `day` values in events.csv.
  3. Repair (service) time: lognormal per service class c, exp(mu_c + sigma_c * Z).
     Classes: A, B (type B by Technician 2), C, B3 (type B by Technician 3).
     Estimate: maximum likelihood with right-censoring. Completed repairs (depart event
     in events.csv): x = depart minus start; repairs in progress at day end (no depart):
     right-censored at 480 minus start.
  2. Job type: categorical, p_k = arrivals of type k over all days / all arrivals.
     Type from the `type` column of the arrive events in events.csv if present,
     otherwise from history.jsonl.
  4, 5: no parameters to fit.
"""
import csv
import json
import os
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

TYPES = ("A", "B", "C")
CLASSES = ("A", "B", "C", "B3")
N_PERIODS = 16
PERIOD_MIN = 30.0
DAY_MIN = 480.0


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


def _t_day(row, has_period):
    """Time from the start of the day in minutes (see Input models, Times)."""
    t = float(row["time"])
    if has_period:
        return PERIOD_MIN * int(row["period"]) + t
    return t


def _period_of(t_day):
    """Period of the day of a time from the start of the day."""
    return int(t_day // PERIOD_MIN)


def _fit_lognormal_censored(done, censored):
    """Maximum-likelihood mu, sigma of a lognormal with right-censored data.

    done: service times of completed repairs (x).
    censored: censoring times c_i of repairs still in progress at day end.
    Maximizes sum ln phi((ln x - mu)/sigma) - ln x - ln sigma over completed repairs
    plus sum ln(1 - Phi((ln c - mu)/sigma)) over censored repairs, sigma > 0.
    """
    lx = np.log(np.asarray(done, dtype=float))
    lc = np.log(np.asarray(censored, dtype=float))

    def neg_loglik(theta):
        mu, sigma = float(theta[0]), float(theta[1])
        ll = float(np.sum(norm.logpdf((lx - mu) / sigma) - lx - np.log(sigma)))
        if lc.size:
            ll += float(np.sum(norm.logsf((lc - mu) / sigma)))
        return -ll

    x0 = np.array([float(lx.mean()), max(float(lx.std()), 1e-3)])
    res = minimize(neg_loglik, x0, method="L-BFGS-B",
                   bounds=[(None, None), (1e-6, None)],
                   options={"maxiter": 1000, "ftol": 1e-12, "gtol": 1e-9})
    return float(res.x[0]), float(res.x[1])


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    events = _read_events(data_dir)
    # Times: time from the day start (see Input models, Times).
    has_period = bool(events) and "period" in events[0]
    has_type = bool(events) and "type" in events[0]

    # Job type of each arrival, keyed by (day, id): the `type` column of the arrive
    # events in events.csv if present, otherwise the arrivals in history.jsonl.
    job_type = {}
    if has_type:
        for e in events:
            if e["event"].strip() == "arrive":
                job_type[(int(e["day"]), int(e["id"]))] = e["type"].strip()
    else:
        for r in _read_history(data_dir):
            day = int(r["day"])
            for a in r["arrivals"]:
                job_type[(day, int(a["id"]))] = a["type"]

    # Number of days: distinct day values in events.csv.
    n_days = len({int(e["day"]) for e in events})

    # 1. Arrival rate per period (jobs per minute), counts from the arrive events of events.csv.
    arr_count = np.zeros(N_PERIODS)
    for e in events:
        if e["event"].strip() == "arrive":
            arr_count[_period_of(_t_day(e, has_period))] += 1
    arrival_rate = []
    for p in range(N_PERIODS):
        if n_days > 0:
            arrival_rate.append(float(arr_count[p] / (n_days * PERIOD_MIN)))
        else:
            arrival_rate.append(0.0)

    # 2. Job type probabilities: share of arrivals of each type over all days.
    type_count = {k: 0 for k in TYPES}
    for e in events:
        if e["event"].strip() == "arrive":
            type_count[job_type[(int(e["day"]), int(e["id"]))]] += 1
    n_arr = sum(type_count.values())
    if n_arr == 0:
        raise ValueError(f"no arrivals in {data_dir}")
    type_probs = {k: float(type_count[k] / n_arr) for k in TYPES}

    # 3. Lognormal service time per service class: MLE with right-censoring.
    # Every started repair: completed (depart event) gives x = depart - start;
    # in progress at day end (no depart) is right-censored at 480 - start.
    ev_start = {}
    ev_depart = {}
    for e in events:
        ev = e["event"].strip()
        if ev in ("start", "depart"):
            key = (int(e["day"]), int(e["id"]), int(e["server"]))
            t_day = _t_day(e, has_period)
            if ev == "start":
                ev_start[key] = t_day
            else:
                ev_depart[key] = t_day
    done = {c: [] for c in CLASSES}
    censored = {c: [] for c in CLASSES}
    for key, s in ev_start.items():
        day, job_id, server = key
        c = _service_class(job_type[(day, job_id)], server)
        if key in ev_depart:
            x = ev_depart[key] - s
            if x > 0.0:
                done[c].append(x)
        else:
            c_i = DAY_MIN - s
            if c_i > 0.0:
                censored[c].append(c_i)
    service = {}
    for c in CLASSES:
        n_c = len(done[c]) + len(censored[c])
        if n_c == 0:
            raise ValueError(f"no repairs in service class {c} in {data_dir}")
        if not done[c]:
            raise ValueError(f"no completed repairs in service class {c} in {data_dir}")
        mu, sigma = _fit_lognormal_censored(done[c], censored[c])
        service[c] = {"n": int(n_c), "n_censored": len(censored[c]),
                      "mu": mu, "sigma": sigma}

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
