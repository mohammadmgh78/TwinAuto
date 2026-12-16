"""Estimate the help-desk input models from a folder in the data/ format.

Arrivals: one homogeneous Poisson rate per 30-minute period p = 0..15,
    lambda_p = (arrivals in period p, all days, balkers included) / (30 * number of days).
Service:  one lognormal for all periods and servers, fitted by maximum likelihood
    mu = mean(ln T), sigma = std(ln T) with divisor n.

Run as a script to write sim/params.json for the data/ folder:
    python sim/fit.py            (uses <builder>/data)
    python sim/fit.py <data_dir>
"""

import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LENGTH = 30.0


def _read_history(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(os.path.join(data_dir, "history.jsonl"))
    if not rows:
        raise ValueError("history.jsonl contains no records")

    n_days = len({int(r["day"]) for r in rows})
    counts = np.zeros(N_PERIODS, dtype=float)
    services = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        services.extend(float(x) for x in (r.get("service") or []))

    arrival_rate = counts / (PERIOD_LENGTH * n_days)

    T = np.asarray(services, dtype=float)
    if T.size == 0 or np.any(T <= 0):
        raise ValueError("service requirements must be non-empty and strictly positive")
    lnT = np.log(T)
    mu = float(lnT.mean())
    sigma = float(lnT.std(ddof=0))

    return {
        "arrival_rate": [float(x) for x in arrival_rate],
        "service_mu": mu,
        "service_sigma": sigma,
        "n_days": int(n_days),
        "n_arrivals_per_period": [int(c) for c in counts],
        "n_service": int(T.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    default_data = os.path.join(os.path.dirname(here), "data")
    data_dir = sys.argv[1] if len(sys.argv) > 1 else default_data
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", os.path.join(here, "params.json"))
