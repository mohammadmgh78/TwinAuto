"""Estimate the input models of the help desk simulator.

Input models (System description, "Input models"):
  * Arrivals: Poisson process with piecewise-constant rate per half-hour period.
      lambda_p = (arrivals in period p over all days, balks included)
                 / (minutes of period p over all days)
  * Service requirements: lognormal, ln S = mu + sigma Z, fitted by maximum
      likelihood on all service requirements in the data:
      mu = mean(ln S), sigma = population std (divide by n) of ln S.

Only history.jsonl is used. Its arrivals and service lists are recorded inputs.
"""
import json
import math
import os
import sys

import numpy as np

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    n_arrivals = [0] * N_PERIODS   # arrivals in period p over all days (balks included)
    n_records = [0] * N_PERIODS    # number of (day, period) records for period p
    log_service = []

    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            n_arrivals[p] += len(rec.get('arrivals') or [])
            n_records[p] += 1
            for s in rec.get('service') or []:
                s = float(s)
                if not s > 0.0:
                    raise ValueError(f'non-positive service requirement {s!r} in {path}')
                log_service.append(math.log(s))

    for p in range(N_PERIODS):
        if n_records[p] == 0:
            raise ValueError(f'no records for period {p} in {path}')

    # Poisson rate per minute, MLE: total arrivals / total minutes of the period.
    arrival_rate = [n_arrivals[p] / (PERIOD_MINUTES * n_records[p]) for p in range(N_PERIODS)]

    if not log_service:
        raise ValueError(f'no service requirements in {path}')
    ls = np.asarray(log_service, dtype=float)
    mu = float(ls.mean())
    sigma = float(np.sqrt(np.mean((ls - mu) ** 2)))   # divide by n (MLE)

    return {
        'arrival_rate': arrival_rate,              # lambda_p, per minute, p = 0..15
        'service_mu': mu,                          # lognormal mu
        'service_sigma': sigma,                    # lognormal sigma
        'n_arrivals_by_period': n_arrivals,
        'n_minutes_by_period': [PERIOD_MINUTES * n for n in n_records],
        'n_service_requirements': len(log_service),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    base = os.path.dirname(here)
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(base, 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
