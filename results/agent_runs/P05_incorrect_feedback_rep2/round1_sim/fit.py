"""Estimate the input models of the call-center simulator from history.jsonl.

fit(data_dir) -> dict of parameters (JSON-serializable), used by simulator.py.
"""
import json
import math
import os

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0

# Logic / behaviour parameters inferred from the historical data (see
# sim/README.md for the evidence).  They describe how the system works rather
# than input distributions, so they are kept fixed here.
LOGIC_DEFAULTS = {
    "cutoff": 3.0,            # Standard priority cutoff (minutes)
    "rule": "F1",             # dispatch rule as described by the manager
    "break_agent": 1,         # Agent 2 (index 1) ...
    "break_start": 150.0,     # ... takes no new call from minute 150 (period 5)
    "break_end": 210.0,       # ... until minute 210 (start of period 7)
    "patience": {"P": 1e9, "S": 1.0},   # mean patience (min); Premium never hang up
    "patience_shape": 1.0,
    "retry_p": 0.85,          # P(call back) after a Standard customer hangs up
    "retry_delay": 3.0,       # mean delay before calling back (min)
    "retry_shape": 1.0,
}


def _read(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    recs = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    return recs


def _ok(v):
    return v is not None and not (isinstance(v, float) and math.isnan(v))


def fit(data_dir) -> dict:
    recs = _read(data_dir)

    # ---- arrival rates: Poisson, piecewise constant per period and class ----
    cnt_p = np.zeros(N_PERIODS)
    cnt_s = np.zeros(N_PERIODS)
    n = np.zeros(N_PERIODS)
    for r in recs:
        p = int(r["period"])
        cnt_p[p] += len(r["arrivals_premium"])
        cnt_s[p] += len(r["arrivals_standard"])
        n[p] += 1
    n = np.maximum(n, 1)
    lam_p = (cnt_p / n / PERIOD_LEN).tolist()
    lam_s = (cnt_s / n / PERIOD_LEN).tolist()

    # ---- service times: lognormal, longer for customers who waited >= 3 min ----
    # "short-wait" calls: periods in which every customer who started service
    # had zero wait (all recorded outputs are 0 or NaN)
    short = []
    long_ = []
    for r in recs:
        if not r["service"]:
            continue
        ys = [v for v in (r["y1"], r["y2"]) if _ok(v)]
        if ys and all(v == 0 for v in ys):
            short += r["service"]
        elif ys and min(ys) >= 10 and len(r["state"]["queue"]) >= 3:
            # heavily congested period: (almost) everybody waited >= 3 min
            long_ += r["service"]
    allsvc = np.log(np.concatenate([np.asarray(r["service"], float) for r in recs if r["service"]]))
    if len(short) >= 20:
        ls = np.log(short)
        mu0, sig0 = float(ls.mean()), float(ls.std(ddof=1))
    else:
        mu0, sig0 = float(np.quantile(allsvc, 0.3)), float(allsvc.std(ddof=1))
    if len(long_) >= 20:
        ll = np.log(long_)
        mu1, sig1 = float(ll.mean()), float(ll.std(ddof=1))
    else:
        mu1, sig1 = float(allsvc.mean()), float(allsvc.std(ddof=1))

    params = {
        "lam_P": lam_p,
        "lam_S": lam_s,
        "mu0": mu0,
        "sig0": sig0,
        "mu1": mu1,
        "sig1": sig1,
        "svc_thr": 3.0,
    }
    params.update(json.loads(json.dumps(LOGIC_DEFAULTS)))
    return params


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    prm = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(prm, f, indent=1)
    print(json.dumps(prm, indent=1))
