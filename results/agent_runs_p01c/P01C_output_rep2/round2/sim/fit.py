"""Fit the input models named in the System description (CLAUDE.md).

Arrivals: piecewise-constant-rate Poisson process, one rate per half-hour period
          (0-15), rate = mean arrivals (incl. balks) in that period over days / 30.
Service:  i.i.d. lognormal, ML fit on all recorded service requirements pooled
          (mu = mean of log S, sigma = population std of log S).
"""
import json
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
    rows = _load_history(data_dir)

    # --- arrivals: per-period mean count over days / 30 min ---
    counts = {p: [] for p in range(N_PERIODS)}
    for r in rows:
        counts[int(r["period"])].append(len(r.get("arrivals") or []))
    rates = []
    n_days = []
    for p in range(N_PERIODS):
        c = counts[p]
        rates.append(float(np.mean(c)) / PERIOD_LEN if c else 0.0)
        n_days.append(len(c))

    # --- service: lognormal MLE, all periods pooled ---
    s = np.array([x for r in rows for x in (r.get("service") or [])], dtype=float)
    s = s[s > 0]
    logs = np.log(s)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))  # MLE

    return {
        "period_length": PERIOD_LEN,
        "arrival_rates": rates,          # per minute, index = period 0..15
        "arrival_days_per_period": n_days,
        "service": {"dist": "lognormal", "mu": mu, "sigma": sigma, "n": int(s.size)},
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
