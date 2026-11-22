"""Fit input models: per-period Poisson arrival rates per class, lognormal service."""
import json
import os
import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    path = os.path.join(data_dir, "history.jsonl")
    cnt_p = np.zeros(N_PERIODS)
    cnt_s = np.zeros(N_PERIODS)
    n_obs = np.zeros(N_PERIODS)
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            k = int(r["period"])
            n_obs[k] += 1
            cnt_p[k] += len(r.get("arrivals_premium") or [])
            cnt_s[k] += len(r.get("arrivals_standard") or [])
            services.extend(x for x in (r.get("service") or []) if x is not None and x > 0)
    n_obs = np.maximum(n_obs, 1)
    rate_p = (cnt_p / n_obs / PERIOD_LEN).tolist()
    rate_s = (cnt_s / n_obs / PERIOD_LEN).tolist()
    logs = np.log(np.asarray(services, dtype=float))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=1)) if len(logs) > 1 else 0.5
    return {
        "rate_premium": rate_p,  # per minute, per period
        "rate_standard": rate_s,
        "service_mu": mu,
        "service_sigma": sigma,
        **_fit_cutoff(data_dir),
    }


def _fit_cutoff(data_dir):
    """Infer the Standard-wait cutoff from the event log.

    The log shows the routing rule holds but the cutoff varies from day to day.
    For each day we bracket the cutoff between the largest oldest-Standard wait at
    which a Premium was chosen and the smallest at which a Standard was chosen
    (with both classes waiting), and take the midpoint. Daily cutoffs are modelled
    as Uniform(lo, hi), with bounds from the unbiased uniform-range estimator.
    """
    import pandas as pd
    hist = {}
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                hist[(r["day"], r["period"])] = r
    ev_path = os.path.join(data_dir, "events.csv")
    if not os.path.exists(ev_path):
        return {"cutoff": 3.0, "cutoff_lo": 3.0, "cutoff_hi": 3.0}
    ev = pd.read_csv(ev_path)
    ev["o"] = ev["event"].map({"depart": 0, "arrive": 1, "start": 2})
    per_day = {}
    for (d, p), g in ev.groupby(["day", "period"], sort=False):
        st = hist.get((d, p), {}).get("state", {"queue": []})
        q = {-(i + 1): (c["arr"], c["cls"]) for i, c in enumerate(st.get("queue", []))}
        lo_hi = per_day.setdefault(d, [-np.inf, np.inf])
        for r in g.sort_values(["time", "o"], kind="stable").itertuples(index=False):
            if r.event == "arrive":
                q[r.customer] = (r.time, r[6])  # column 6 = class
            elif r.event == "start":
                if r.customer not in q:
                    continue
                a, c = q.pop(r.customer)
                P = [v[0] for v in q.values() if v[1] == "P"]
                S = [v[0] for v in q.values() if v[1] == "S"]
                (P if c == "P" else S).append(a)
                if P and S:
                    wS = r.time - min(S)
                    if c == "P":
                        lo_hi[0] = max(lo_hi[0], wS)
                    else:
                        lo_hi[1] = min(lo_hi[1], wS)
    est = []
    for lo, hi in per_day.values():
        if np.isfinite(lo) and np.isfinite(hi):
            est.append(0.5 * (lo + hi) if lo <= hi else lo)
        elif np.isfinite(lo):
            est.append(lo)
        elif np.isfinite(hi):
            est.append(hi)
    if not est:
        return {"cutoff": 3.0, "cutoff_lo": 3.0, "cutoff_hi": 3.0}
    est = np.asarray(est)
    n = len(est)
    mn, mx = float(est.min()), float(est.max())
    ext = (mx - mn) / (n - 1) if n > 1 else 0.0
    return {"cutoff": float(est.mean()), "cutoff_lo": max(mn - ext, 0.0),
            "cutoff_hi": mx + ext, "cutoff_daily": est.tolist()}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=2)
    print(json.dumps(p, indent=2))
