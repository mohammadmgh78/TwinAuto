"""Estimate input models for the call-center simulation.

Arrivals: non-homogeneous Poisson process per class, piecewise constant over
the half-hour periods (rate = mean count per period / 30 min).
Service: lognormal (both classes), maximum-likelihood fit on log durations.
"""
import json
import os

import numpy as np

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
    n_periods = max(int(r["period"]) for r in rows) + 1
    cntP = np.zeros(n_periods)
    cntS = np.zeros(n_periods)
    nobs = np.zeros(n_periods)
    services = []
    for r in rows:
        p = int(r["period"])
        nobs[p] += 1
        cntP[p] += len(r.get("arrivals_premium") or [])
        cntS[p] += len(r.get("arrivals_standard") or [])
        services.extend(float(x) for x in (r.get("service") or []))
    nobs_safe = np.where(nobs > 0, nobs, 1)
    rateP = cntP / (nobs_safe * PERIOD_LEN)
    rateS = cntS / (nobs_safe * PERIOD_LEN)
    s = np.asarray([x for x in services if x > 0], dtype=float)
    logs = np.log(s)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))
    return {
        "period_length": PERIOD_LEN,
        "n_periods": int(n_periods),
        "rate_premium": [float(x) for x in rateP],   # arrivals per minute
        "rate_standard": [float(x) for x in rateS],
        "service_lognorm_mu": mu,
        "service_lognorm_sigma": sigma,
        "service_mean": float(np.exp(mu + sigma ** 2 / 2)),
        "n_servers": 3,
        "standard_wait_threshold": 5.0,
        "n_service_obs": int(len(s)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
