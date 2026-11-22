"""Fit the input models of the call-center simulator from history.jsonl.

- Arrivals: per class, a Poisson process with a constant rate in each of the 16
  half-hour periods (MLE = count / exposure).
- Service: lognormal, common to both classes and all agents (MLE on log scale).
  The data clearly reject the exponential model (CV ~0.5, not 1).
"""
import json
import os
import sys

import numpy as np

PERIOD_LEN = 30.0
N_PERIODS = 16


def _load(data_dir):
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def _fit_threshold(data_dir, H):
    """Estimate the Standard waiting-time threshold from dispatch decisions in
    events.csv: at each start with both classes waiting, record the head
    Standard customer's wait and which class was chosen. The threshold lies
    between the largest wait at which Premium was still chosen and the
    smallest wait at which Standard was chosen."""
    path = os.path.join(data_dir, "events.csv")
    if not os.path.exists(path):
        return None
    import pandas as pd
    ev = pd.read_csv(path)
    hist = {(int(h["day"]), int(h["period"])): h for h in H}
    max_p, min_s = -np.inf, np.inf
    for (d, p), g in ev.groupby(["day", "period"], sort=False):
        h = hist.get((int(d), int(p)))
        if h is None:
            continue
        waiting = {-(i + 1): (c["arr"], c["cls"]) for i, c in enumerate(h["state"]["queue"])}
        for t, e, c, cls in zip(g["time"], g["event"], g["customer"], g["class"]):
            if e == "arrive":
                waiting[c] = (t, cls)
            elif e == "start" and c in waiting:
                ch = waiting.pop(c)
                ws = [t - a for a, k in waiting.values() if k == "S"]
                wp = [a for a, k in waiting.values() if k == "P"]
                if ch[1] == "P" and ws:
                    max_p = max(max_p, max(ws))
                elif ch[1] == "S" and wp:
                    min_s = min(min_s, t - ch[0])
    if not np.isfinite(min_s):
        return None  # never observed Standard overtaking: strict priority
    if not np.isfinite(max_p):
        return float(min_s)
    return float(0.5 * (max_p + min_s)) if max_p < min_s else float(min_s)


def fit(data_dir) -> dict:
    H = _load(data_dir)
    cnt_p = np.zeros(N_PERIODS)
    cnt_s = np.zeros(N_PERIODS)
    expo = np.zeros(N_PERIODS)
    services = []
    for h in H:
        p = int(h["period"])
        cnt_p[p] += len(h["arrivals_premium"])
        cnt_s[p] += len(h["arrivals_standard"])
        expo[p] += PERIOD_LEN
        services.extend(h["service"])
    expo = np.where(expo > 0, expo, np.nan)
    rate_p = np.nan_to_num(cnt_p / expo, nan=float(np.nansum(cnt_p) / np.nansum(expo)))
    rate_s = np.nan_to_num(cnt_s / expo, nan=float(np.nansum(cnt_s) / np.nansum(expo)))
    ls = np.log(np.asarray(services, dtype=float))
    return {
        "arrival_rate_premium": rate_p.tolist(),
        "arrival_rate_standard": rate_s.tolist(),
        "standard_wait_threshold": _fit_threshold(data_dir, H),
        "service": {"dist": "lognormal", "mu": float(ls.mean()), "sigma": float(ls.std())},
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
