"""Estimate the input models of the help desk simulation from history.jsonl.

Input models (see CLAUDE.md, System description, *Input models*):
  1. Arrivals: Poisson process, one constant rate per half-hour period (16 rates).
     MLE of each rate = (arrivals in that period, balkers included) / (observed
     exposure of that period in minutes).
  2. Service requirements: lognormal, requirement = exp(X), X ~ Normal(mu, sigma).
     MLE of mu and sigma from the log of all recorded service requirements.
  3. Remaining service of customers in service at t_start: no parameters; it uses
     the lognormal of item 2 (handled in simulator.py).
"""

import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LENGTH = 30.0  # minutes


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), "history.jsonl")

    arrival_counts = [0] * N_PERIODS
    period_exposure_count = [0] * N_PERIODS  # number of recorded days for each period of the day
    services = []

    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f"period out of range: {p}")
            period_exposure_count[p] += 1
            arrival_counts[p] += len(rec.get("arrivals") or [])
            services.extend(float(s) for s in (rec.get("service") or []))

    # Arrival rates per minute, one per period of the day.
    arrival_rate_per_min = []
    for p in range(N_PERIODS):
        if period_exposure_count[p] == 0:
            raise ValueError(f"no history for period {p}; cannot estimate its rate")
        exposure = period_exposure_count[p] * PERIOD_LENGTH
        arrival_rate_per_min.append(arrival_counts[p] / exposure)

    # Lognormal service requirements: MLE on the log scale.
    s = np.asarray(services, dtype=float)
    s_pos = s[s > 0.0]
    if s_pos.size < 2:
        raise ValueError("not enough positive service requirements to fit a lognormal")
    logs = np.log(s_pos)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))  # MLE of the normal standard deviation

    return {
        "arrival_rate_per_min": [float(r) for r in arrival_rate_per_min],
        "mu": mu,
        "sigma": sigma,
        "n_service": int(s_pos.size),
        "n_service_nonpositive_dropped": int(s.size - s_pos.size),
        "n_periods_observed": [int(c) for c in period_exposure_count],
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(f"wrote {out}")
    print(json.dumps(params, indent=2))
