"""Fit the input models named in the System description (CLAUDE.md).

Arrivals: piecewise-constant-rate Poisson process, one rate per half-hour period
          (rate = mean number of recorded arrivals in the period over all days / 30 min,
          balked arrivals included).
Service:  i.i.d. lognormal, MLE of (mu, sigma) of log service time on all recorded
          service requirements.
"""
import json
import os

import numpy as np

PERIOD_LEN = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    counts = {p: [] for p in range(N_PERIODS)}
    services = []
    with open(os.path.join(data_dir, "history.jsonl"), "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            counts.setdefault(p, []).append(len(rec.get("arrivals") or []))
            services.extend(float(s) for s in (rec.get("service") or []))

    rates = []
    for p in range(N_PERIODS):
        c = counts.get(p, [])
        rates.append(float(np.mean(c)) / PERIOD_LEN if c else 0.0)

    logs = np.log(np.asarray([s for s in services if s > 0], dtype=float))
    mu = float(np.mean(logs))
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))  # MLE (ddof=0)

    return {
        "period_length": PERIOD_LEN,
        "arrival_rate_per_min": rates,
        "service_lognormal": {"mu": mu, "sigma": sigma},
        "n_service_obs": int(len(logs)),
        "n_days_per_period": [len(counts.get(p, [])) for p in range(N_PERIODS)],
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
