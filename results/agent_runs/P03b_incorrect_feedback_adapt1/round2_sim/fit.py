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
            cnt_p[k] += len(r.get("arrivals_premium") or [])
            cnt_s[k] += len(r.get("arrivals_standard") or [])
            n_obs[k] += 1
            services.extend(float(x) for x in (r.get("service") or []) if x is not None and x > 0)
    n_obs = np.maximum(n_obs, 1)
    rate_p = (cnt_p / n_obs / PERIOD_LEN).tolist()
    rate_s = (cnt_s / n_obs / PERIOD_LEN).tolist()
    logs = np.log(np.asarray(services))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=1))
    return {
        "rate_premium": rate_p,   # arrivals per minute, per period
        "rate_standard": rate_s,
        "service_mu": mu,         # lognormal parameters of service time (minutes)
        "service_sigma": sigma,
        "cutoff": 3.0,
        **_fit_cutoff(data_dir),
    }


def _fit_cutoff(data_dir):
    """Infer each day's Standard-priority cutoff from the event log.

    At every service start where both classes are waiting, record the wait of the
    longest-waiting Standard customer (sw) and which class was taken. Per day the
    cutoff lies in (max sw when Premium taken, min sw when Standard taken].
    The day cutoffs vary across days; model them as Uniform(lo, hi).
    """
    import pandas as pd
    ev_path = os.path.join(data_dir, "events.csv")
    hist_path = os.path.join(data_dir, "history.jsonl")
    if not os.path.exists(ev_path):
        return {}
    states = {}
    with open(hist_path) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                states[(int(r["day"]), int(r["period"]))] = r["state"]
    ev = pd.read_csv(ev_path)
    bounds = {}  # day -> [maxP, minS]
    for (day, per), g in ev.groupby(["day", "period"], sort=False):
        st = states.get((int(day), int(per)), {"queue": []})
        waiting = {-(i + 1): (float(c["arr"]), c["cls"]) for i, c in enumerate(st.get("queue", []))}
        for cust, event, t, cls in zip(g["customer"], g["event"], g["time"], g["class"]):
            if event == "arrive":
                waiting[cust] = (float(t), cls)
            elif event == "start":
                if cust not in waiting:
                    continue
                s_arr = [v[0] for v in waiting.values() if v[1] == "S"]
                has_p = any(v[1] == "P" for v in waiting.values())
                if s_arr and has_p:
                    sw = float(t) - min(s_arr)
                    b = bounds.setdefault(int(day), [0.0, np.inf])
                    if cls == "S":
                        b[1] = min(b[1], sw)
                    else:
                        b[0] = max(b[0], sw)
                waiting.pop(cust, None)
    pts = [0.5 * (lo + hi) for lo, hi in bounds.values() if np.isfinite(hi) and hi >= lo]
    if len(pts) < 2:
        return {}
    a, b = min(pts), max(pts)
    ext = (b - a) / (len(pts) - 1)
    return {"cutoff_dist": "uniform", "cutoff_lo": max(a - ext, 0.0), "cutoff_hi": b + ext,
            "cutoff_days": {str(d): [lo, (hi if np.isfinite(hi) else None)] for d, (lo, hi) in bounds.items()}}


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=2)
    print(json.dumps(p, indent=2))
