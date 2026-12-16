"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (see CLAUDE.md, System description, Input models):
  1. Arrivals: Poisson, one rate lambda_p per half-hour period p = 0..15.
     lambda_p = (arrivals in period p, incl. balked, summed over days)
                / (number of distinct days * 30).
  2. Service requirements: lognormal, S = exp(mu + sigma Z).
     mu, sigma = mean and population std (divisor n) of ln(s) over all
     `service` values in history.jsonl.

Usage:  python sim/fit.py <data_dir> <out_json>
"""
import json
import math
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), 'history.jsonl')
    counts = [0] * N_PERIODS
    days = set()
    log_services = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            days.add(rec['day'])
            counts[p] += len(rec.get('arrivals') or [])
            for s in rec.get('service') or []:
                log_services.append(math.log(float(s)))

    n_days = len(days)
    lam = [counts[p] / (n_days * PERIOD_MINUTES) for p in range(N_PERIODS)]

    x = np.asarray(log_services, dtype=float)
    mu = float(x.mean())
    sigma = float(np.sqrt(np.mean((x - mu) ** 2)))  # divisor n (MLE)

    return {
        'lambda': [float(v) for v in lam],
        'mu': mu,
        'sigma': sigma,
    }


if __name__ == '__main__':
    data_dir = sys.argv[1] if len(sys.argv) > 1 else 'data'
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'params.json')
    params = fit(data_dir)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
