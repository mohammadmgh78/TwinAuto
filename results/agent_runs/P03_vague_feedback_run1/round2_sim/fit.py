"""Fit input models for the call-center simulator.

Model:
  * Arrivals: per class, non-homogeneous Poisson with a constant rate in each
    of the 16 half-hour periods (rate = mean count / 30 min over the days).
  * Service: i.i.d. lognormal durations (same for both classes and all agents).
  * Priority logic: Premium first, except that each Standard customer has a
    personal "max wait" tolerance tau ~ Normal(mu, sd). When an agent becomes
    free and some waiting Standard customer has waited >= its tau, the
    first-in-line Standard customer is served; otherwise the first Premium
    (FIFO within class). tau is estimated by maximum likelihood from the
    agent-choice decisions in the event log.
"""
import json
import os

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load(data_dir):
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        hist = [json.loads(l) for l in f if l.strip()]
    events = pd.read_csv(os.path.join(data_dir, "events.csv"))
    return hist, events


def _fit_arrivals(hist):
    rates = {}
    for key, cls in (("arrivals_premium", "P"), ("arrivals_standard", "S")):
        tot = np.zeros(N_PERIODS)
        n = np.zeros(N_PERIODS)
        for h in hist:
            tot[h["period"]] += len(h[key])
            n[h["period"]] += 1
        lam = np.where(n > 0, tot / np.maximum(n, 1) / PERIOD_LEN, np.nan)
        # fill any missing period with overall mean
        if np.any(np.isnan(lam)):
            lam[np.isnan(lam)] = np.nanmean(lam) if np.any(~np.isnan(lam)) else 0.0
        rates[cls] = [float(x) for x in lam]
    return rates


def _fit_service(hist):
    x = np.concatenate([np.asarray(h["service"], float) for h in hist if h["service"]])
    x = x[x > 0]
    lx = np.log(x)
    return {"mu": float(lx.mean()), "sigma": float(lx.std(ddof=0))}


def _decisions(hist, events):
    """Extract decisions where an agent chose between waiting P and S customers.

    Returns list of (chose_S, [(wait_j, lower_j) for each waiting S]), where
    lower_j is the largest wait at which customer j was previously passed over.
    """
    decs = []
    events = events.rename(columns={"class": "cls"})
    ev_groups = {k: g for k, g in events.groupby(["day", "period"], sort=False)}
    days = sorted({h["day"] for h in hist})
    for day in days:
        passed = {}
        hs = sorted([h for h in hist if h["day"] == day], key=lambda h: h["period"])
        for h in hs:
            p = h["period"]
            ev = ev_groups.get((day, p))
            if ev is None:
                continue
            ev = ev.sort_values("time", kind="stable")
            arr = {}
            for i, c in enumerate(h["state"]["queue"]):
                arr[-(i + 1)] = (round(c["arr"] + PERIOD_LEN * p, 4), c["cls"])
            for r in ev[ev.event == "arrive"].itertuples():
                arr[r.customer] = (round(r.time + PERIOD_LEN * p, 4), r.cls)
            queue = [-(i + 1) for i in range(len(h["state"]["queue"]))]
            for r in ev.itertuples():
                if r.event == "arrive":
                    queue.append(r.customer)
                elif r.event == "start":
                    if r.customer not in queue or r.customer not in arr:
                        continue
                    t = r.time + PERIOD_LEN * p
                    c = arr[r.customer][1]
                    Ps = [x for x in queue if arr[x][1] == "P"]
                    Ss = [x for x in queue if arr[x][1] == "S"]
                    if Ps and Ss:
                        info = [(t - arr[x][0], passed.get(arr[x][0], 0.0)) for x in Ss]
                        decs.append((c == "S", info))
                        if c == "P":
                            for x in Ss:
                                passed[arr[x][0]] = t - arr[x][0]
                    queue.remove(r.customer)
    return decs


def _fit_tolerance(decs):
    if len(decs) < 5:
        return {"mu": 4.0, "sd": 1.3}
    y = np.array([d[0] for d in decs], bool)
    idx = np.concatenate([[i] * len(d[1]) for i, d in enumerate(decs)]).astype(int)
    w = np.concatenate([[a for a, _ in d[1]] for d in decs])
    L = np.concatenate([[b for _, b in d[1]] for d in decs])
    n = len(decs)

    def nll(th):
        mu, lsd = th
        sd = np.exp(lsd)
        lsw = norm.logsf(w, mu, sd)
        lsL = norm.logsf(L, mu, sd)
        terms = np.minimum(lsw - lsL, 0.0)
        logsurv = np.bincount(idx, weights=terms, minlength=n)
        logsurv = np.clip(logsurv, -50, -1e-12)
        ll = np.where(y, np.log(-np.expm1(logsurv)), logsurv)
        return -ll.sum()

    r = minimize(nll, [4.0, np.log(1.3)], method="Nelder-Mead",
                 options={"xatol": 1e-5, "fatol": 1e-6, "maxiter": 2000})
    return {"mu": float(r.x[0]), "sd": float(np.exp(r.x[1]))}


def fit(data_dir) -> dict:
    hist, events = _load(data_dir)
    params = {
        "arrival_rates": _fit_arrivals(hist),
        "service": _fit_service(hist),
        "tolerance": _fit_tolerance(_decisions(hist, events)),
        "n_servers": 3,
        "period_len": PERIOD_LEN,
    }
    return params


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=2)
    print(json.dumps(p, indent=2))
