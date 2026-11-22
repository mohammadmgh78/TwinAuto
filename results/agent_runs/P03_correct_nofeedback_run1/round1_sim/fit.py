"""Estimate the input models of the call-center simulation from historical data.

Input models:
  * Arrivals: non-homogeneous Poisson process per class, piecewise constant
    over the 16 half-hour periods (MLE rate = mean count / 30 min).
  * Service: lognormal, common to both classes (MLE on log durations).
  * theta: not recorded; prior Uniform(3, 7) minutes, as stated by the manager.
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

    rates = {}
    counts_out = {}
    for key, cls in (("arrivals_premium", "P"), ("arrivals_standard", "S")):
        r = []
        n_obs = []
        for p in range(N_PERIODS):
            counts = [len(h.get(key) or []) for h in rows if int(h["period"]) == p]
            if counts:
                r.append(float(np.mean(counts)) / PERIOD_LEN)
            else:
                # no observation for this period: fall back to overall mean
                allc = [len(h.get(key) or []) for h in rows]
                r.append(float(np.mean(allc)) / PERIOD_LEN if allc else 0.0)
            n_obs.append(len(counts))
        rates[cls] = r
        counts_out[cls] = n_obs

    services = np.concatenate(
        [np.asarray(h.get("service") or [], dtype=float) for h in rows]
    ) if rows else np.array([])
    services = services[np.isfinite(services) & (services > 0)]
    logs = np.log(services)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=1)) if len(logs) > 1 else 0.5

    return {
        "period_length": PERIOD_LEN,
        "n_periods": N_PERIODS,
        "n_servers": 3,
        "arrival_rate_per_min": rates,  # {'P': [16], 'S': [16]}
        "periods_observed": counts_out,
        "service_lognormal": {
            "mu": mu,
            "sigma": sigma,
            "mean": float(np.exp(mu + sigma ** 2 / 2)),
            "n": int(len(services)),
        },
        "theta": {"dist": "uniform", "low": 3.0, "high": 7.0},
        "threshold": {"slope_per_waiting_standard": 0.5, "floor": 1.0},
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
