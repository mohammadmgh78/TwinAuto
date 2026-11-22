"""Estimate input models for the call-center simulator."""
import json
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def _fit_discipline(data_dir, H):
    """Infer the priority rule from the event log.

    Observed rule: Premium has priority, except that a Standard customer who has
    already waited at least `threshold` minutes is served before Premium.
    For every start at which both classes were waiting, record the longest
    Standard wait so far; the threshold separates Premium-chosen from
    Standard-chosen decisions. Returns None if Standard never overtakes
    (pure strict priority).
    """
    path = os.path.join(data_dir, "events.csv")
    if not os.path.exists(path):
        return None
    E = pd.read_csv(path).rename(columns={"class": "cls"})
    hist = {(int(h["day"]), int(h["period"])): h for h in H}
    lo, hi = 0.0, float("inf")  # max wS when P chosen, min wS when S chosen
    for (d, p), g in E.groupby(["day", "period"], sort=False):
        h = hist.get((int(d), int(p)))
        q = (h or {}).get("state", {}).get("queue", []) if h else []
        qP = [float(c["arr"]) for c in q if c["cls"] == "P"]
        qS = [float(c["arr"]) for c in q if c["cls"] == "S"]
        for e in g.itertuples(index=False):
            if e.event == "arrive":
                (qP if e.cls == "P" else qS).append(float(e.time))
            elif e.event == "start":
                t = float(e.time)
                lst = qP if e.cls == "P" else qS
                if qP and qS and qP[0] < t - 1e-9 and qS[0] < t - 1e-9:
                    wS = t - qS[0]
                    if e.cls == "P":
                        lo = max(lo, wS)
                    else:
                        hi = min(hi, wS)
                if lst:
                    lst.pop(0)
    if not np.isfinite(hi):
        return None
    # prefer a round value in (lo, hi]
    for step in (1.0, 0.5, 0.25, 0.1):
        k = np.floor(hi / step) * step
        if lo < k <= hi:
            return float(k)
    return float(hi)


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters.

    Arrivals: non-homogeneous Poisson, piecewise-constant rate per half-hour period
    and class (MLE = mean count / 30).
    Service: lognormal (fitted by MLE on all observed durations, both classes pooled;
    the data show no class or agent dependence and reject the exponential).
    """
    H = _load_history(data_dir)
    counts = {"P": [[] for _ in range(N_PERIODS)], "S": [[] for _ in range(N_PERIODS)]}
    services = []
    for h in H:
        p = int(h["period"])
        counts["P"][p].append(len(h.get("arrivals_premium") or []))
        counts["S"][p].append(len(h.get("arrivals_standard") or []))
        services.extend(float(x) for x in (h.get("service") or []))

    def rates(lst):
        all_n = [n for c in lst for n in c]
        overall = (np.mean(all_n) / PERIOD_LEN) if all_n else 0.0
        return [float(np.mean(c) / PERIOD_LEN) if c else float(overall) for c in lst]

    s = np.asarray(services, dtype=float)
    s = s[s > 0]
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(logs.std())  # MLE
    try:
        thr = _fit_discipline(data_dir, H)
    except Exception:
        thr = None
    return {
        "standard_aging_threshold": thr,
        "period_length": PERIOD_LEN,
        "arrival_rate": {"P": rates(counts["P"]), "S": rates(counts["S"])},
        "service": {"dist": "lognormal", "mu": mu, "sigma": sigma,
                    "mean": float(s.mean()), "n": int(len(s))},
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
