"""Estimate input models for the call-center simulator.

Arrivals: non-homogeneous Poisson, piecewise constant over the 16 half-hour
periods, one rate per class and period (MLE = mean count / 30 min).
Service: lognormal shared by both classes (MLE on log-durations).
"""
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    rows = []
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    rows = _load_history(data_dir)
    cnt = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    n_obs = np.zeros(N_PERIODS)
    services = []
    for r in rows:
        p = int(r["period"])
        n_obs[p] += 1
        cnt["P"][p] += len(r.get("arrivals_premium") or [])
        cnt["S"][p] += len(r.get("arrivals_standard") or [])
        services.extend(r.get("service") or [])

    rates = {}
    for c in ("P", "S"):
        lam = np.where(n_obs > 0, cnt[c] / np.maximum(n_obs, 1) / PERIOD_LEN, 0.0)
        # periods never observed: fall back to the overall mean rate
        if np.any(n_obs == 0) and np.any(n_obs > 0):
            lam[n_obs == 0] = cnt[c].sum() / n_obs.sum() / PERIOD_LEN
        rates[c] = [float(x) for x in lam]

    s = np.asarray(services, dtype=float)
    s = s[s > 0]
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=1)) if len(logs) > 1 else 0.5

    return {
        "period_len": PERIOD_LEN,
        "rate_premium": rates["P"],
        "rate_standard": rates["S"],
        "service_mu": mu,
        "service_sigma": sigma,
        "standard_wait_threshold": 5.0,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
