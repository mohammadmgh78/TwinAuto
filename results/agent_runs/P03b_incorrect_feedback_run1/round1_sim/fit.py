"""Estimate input models for the call-center simulator.

Inputs estimated from a data folder (history.jsonl + events.csv):
  * Premium / Standard arrivals: non-homogeneous Poisson, piecewise constant
    per half-hour period (rate = mean count per period / 30 min).
  * Service durations: lognormal (MLE of log-mean and log-sd), same for both classes.
  * Standard-priority cutoff: the event log shows that the cutoff is NOT always
    3 minutes; it is constant within a day but varies between days. For each
    day we bracket it from the dispatch decisions (Premium chosen while the head
    Standard had waited w  ->  cutoff > w; head Standard chosen while Premium
    was waiting -> cutoff <= w) and fit a Uniform(a, b) day-level distribution.
"""
import json
import os

import numpy as np
import pandas as pd

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        return [json.loads(l) for l in f if l.strip()]


def _cutoff_intervals(data_dir, hist):
    """Per-day bracket (lo, hi) for the Standard cutoff from the event log."""
    path = os.path.join(data_dir, "events.csv")
    if not os.path.exists(path):
        return {}
    E = pd.read_csv(path)
    H = {(h["day"], h["period"]): h for h in hist}
    out = {}
    for (d, p), g in E.groupby(["day", "period"], sort=True):
        h = H.get((int(d), int(p)))
        q = []
        if h is not None:
            q = [[c["arr"], c["cls"], None] for c in h["state"]["queue"]]
        lo, hi = out.get(int(d), (-np.inf, np.inf))
        for r in g.itertuples(index=False):
            ev, t, cid, cls = r.event, float(r.time), int(r.customer), r[6]
            if ev == "arrive":
                q.append([t, cls, cid])
            elif ev == "start":
                act = [x for x in q if x[2] == cid]
                if not act:
                    act = [x for x in q if x[2] is None and x[1] == cls][:1]
                if not act:
                    continue
                a = act[0]
                Ss = [x for x in q if x[1] == "S"]
                Ps = [x for x in q if x[1] == "P"]
                if Ss and Ps:
                    w = t - Ss[0][0]
                    if a[1] == "S":
                        hi = min(hi, w)
                    else:
                        lo = max(lo, w)
                q.remove(a)
        out[int(d)] = (lo, hi)
    return out


def _fit_cutoff(intervals, default=3.0):
    days = list(intervals.values())
    finite = [(lo, hi) for lo, hi in days if np.isfinite(lo) and np.isfinite(hi) and hi >= lo]
    los = [lo for lo, _ in days if np.isfinite(lo)]
    his = [hi for _, hi in days if np.isfinite(hi)]
    if len(finite) >= 2:
        pts = np.array([(lo + hi) / 2 for lo, hi in finite])
        n = len(pts)
        rng_ = pts.max() - pts.min()
        a = pts.min() - rng_ / (n - 1)
        b = pts.max() + rng_ / (n - 1)
    else:
        a = b = default
    # keep consistent with every bracket that is one-sided
    if los:
        b = max(b, max(los))
    if his:
        a = min(a, min(his))
    a = max(a, 0.0)
    if b < a:
        b = a
    return float(a), float(b)


def fit(data_dir) -> dict:
    hist = _load_history(data_dir)
    cnt_p = np.zeros(N_PERIODS)
    cnt_s = np.zeros(N_PERIODS)
    n_obs = np.zeros(N_PERIODS)
    services = []
    for h in hist:
        p = int(h["period"])
        cnt_p[p] += len(h["arrivals_premium"])
        cnt_s[p] += len(h["arrivals_standard"])
        n_obs[p] += 1
        services.extend(h["service"])
    n_obs[n_obs == 0] = 1
    rate_p = (cnt_p / n_obs / PERIOD_LEN).tolist()
    rate_s = (cnt_s / n_obs / PERIOD_LEN).tolist()

    s = np.asarray(services, float)
    s = s[s > 0]
    ls = np.log(s)
    mu = float(ls.mean())
    sigma = float(ls.std(ddof=1)) if len(ls) > 1 else 0.5

    intervals = _cutoff_intervals(data_dir, hist)
    a, b = _fit_cutoff(intervals)

    return {
        "period_length": PERIOD_LEN,
        "rate_premium": rate_p,   # per minute, by period
        "rate_standard": rate_s,  # per minute, by period
        "service_lognorm_mu": mu,
        "service_lognorm_sigma": sigma,
        "cutoff_dist": "uniform",
        "cutoff_low": a,
        "cutoff_high": b,
        "cutoff_day_brackets": {str(k): [None if not np.isfinite(v[0]) else float(v[0]),
                                         None if not np.isfinite(v[1]) else float(v[1])]
                                for k, v in sorted(intervals.items())},
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps({k: v for k, v in params.items() if k != "cutoff_day_brackets"}, indent=2))
