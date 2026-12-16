"""Estimate the input models of the help-desk simulator.

Uses only the recorded inputs in history.jsonl (arrival times and service
requirements) and never reads events.csv.

- Arrivals: piecewise-constant Poisson rate per half-hour period, MLE = N_p / T_p,
  where N_p is the number of recorded arrivals (balked included) in period p and
  T_p is the total observed exposure of period p in minutes.
- Service: lognormal(mu, sigma) MLE on ln(s), pooled over periods and both servers.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0  # minutes


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    data_dir = Path(data_dir)
    n_arr = np.zeros(N_PERIODS)
    exposure = np.zeros(N_PERIODS)   # minutes observed per period
    services = []

    with open(data_dir / "history.jsonl", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            exposure[p] += PERIOD_LEN
            n_arr[p] += len(rec.get("arrivals") or [])
            services.extend(float(s) for s in (rec.get("service") or []))

    rate = np.zeros(N_PERIODS)
    for p in range(N_PERIODS):
        if exposure[p] > 0:
            rate[p] = n_arr[p] / exposure[p]

    logs = np.log(np.asarray(services, dtype=float))
    if logs.size == 0 or np.any(~np.isfinite(logs)):
        raise ValueError("no usable positive service requirements found")
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))   # MLE of the normal sd

    return {
        "arrival_rate": [float(r) for r in rate],   # customers per minute, periods 0..15
        "service_mu": mu,
        "service_sigma": sigma,
        "n_periods": N_PERIODS,
        "fit_info": {
            "n_arrivals_per_period": [int(x) for x in n_arr],
            "exposure_minutes_per_period": [float(x) for x in exposure],
            "n_service": int(logs.size),
        },
    }


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    data = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent / "data"
    params = fit(data)
    with open(here / "params.json", "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps({k: params[k] for k in ("service_mu", "service_sigma")}, indent=2))
    print("arrival_rate per min:", [round(r, 4) for r in params["arrival_rate"]])
