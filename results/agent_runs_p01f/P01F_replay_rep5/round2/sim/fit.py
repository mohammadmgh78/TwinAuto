"""Estimate the input models of the help-desk simulation.

Input models (System description, CLAUDE.md):
  * Arrivals: Poisson process, constant rate per half-hour period, one rate for
    each of the 16 periods, same on every day.
    rate[p] = (arrivals in period p over all days, incl. balked) / (n_days_p * 30).
  * Service: i.i.d. lognormal (no shift), same for both servers and all periods.
    MLE: mu = mean(log s), sigma = sqrt(mean((log s - mu)^2)).
"""
import json
import math
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    rows = []
    with open(os.path.join(data_dir, "history.jsonl"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _load_history(data_dir)

    counts = [0] * N_PERIODS
    n_obs = [0] * N_PERIODS
    services = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        n_obs[p] += 1
        services.extend(float(s) for s in (r.get("service") or []))

    rates = []
    for p in range(N_PERIODS):
        t = n_obs[p] * PERIOD_LEN
        rates.append(counts[p] / t if t > 0 else 0.0)

    s = np.asarray([x for x in services if x > 0], dtype=float)
    if len(s) >= 2:
        logs = np.log(s)
        mu = float(logs.mean())
        sigma = float(logs.std(ddof=0))
    elif len(s) == 1:
        mu, sigma = float(math.log(s[0])), 1e-6
    else:
        mu, sigma = 0.0, 1.0
    sigma = max(sigma, 1e-9)

    return {
        "arrival_rate_per_min": rates,
        "arrival_counts": counts,
        "arrival_n_days": n_obs,
        "service_lognorm_mu": mu,
        "service_lognorm_sigma": sigma,
        "service_n": int(len(s)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
