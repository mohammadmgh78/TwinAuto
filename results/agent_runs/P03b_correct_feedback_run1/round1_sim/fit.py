"""Estimate input models for the call-center simulator."""
import csv
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir. Return a JSON-serializable dict."""
    hist_path = os.path.join(data_dir, "history.jsonl")
    recs = []
    with open(hist_path) as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))

    # Arrivals: nonhomogeneous Poisson, piecewise constant per half-hour period, per class.
    cnt_p = np.zeros(N_PERIODS)
    cnt_s = np.zeros(N_PERIODS)
    n_obs = np.zeros(N_PERIODS)
    services = []
    for r in recs:
        p = int(r["period"])
        cnt_p[p] += len(r.get("arrivals_premium") or [])
        cnt_s[p] += len(r.get("arrivals_standard") or [])
        n_obs[p] += 1
        services.extend(float(x) for x in (r.get("service") or []))
    n_obs = np.maximum(n_obs, 1)
    rate_p = (cnt_p / n_obs / PERIOD_LEN).tolist()  # per minute
    rate_s = (cnt_s / n_obs / PERIOD_LEN).tolist()

    # Service: lognormal, MLE on log durations.
    ls = np.log(np.asarray(services, dtype=float))
    mu = float(ls.mean())
    sigma = float(ls.std(ddof=0))

    # Daily cutoff theta: unknown for future days -> random, uniform prior with
    # minimum-variance-unbiased endpoint estimates.
    thetas = []
    cpath = os.path.join(data_dir, "daily_cutoff.csv")
    if os.path.exists(cpath):
        with open(cpath) as f:
            for row in csv.DictReader(f):
                thetas.append(float(row["cutoff_minutes"]))
    thetas = np.asarray(thetas, dtype=float)
    if len(thetas) >= 2:
        lo, hi = float(thetas.min()), float(thetas.max())
        ext = (hi - lo) / (len(thetas) - 1)
        th_lo, th_hi = max(0.0, lo - ext), hi + ext
    elif len(thetas) == 1:
        th_lo, th_hi = float(thetas[0]), float(thetas[0])
    else:
        th_lo, th_hi = 0.0, 10.0

    return {
        "rate_premium": rate_p,
        "rate_standard": rate_s,
        "service_mu": mu,
        "service_sigma": sigma,
        "theta_lo": th_lo,
        "theta_hi": th_hi,
        "theta_values": thetas.tolist(),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
