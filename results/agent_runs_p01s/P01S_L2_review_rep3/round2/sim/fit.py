"""Estimate the help-desk input models from a data folder.

Arrivals: one Poisson rate per half-hour period p (0..15),
    lambda_p = (number of arrivals in period p) / (30 * number of days).
Service requirements: lognormal(mu, sigma), maximum likelihood on ln(X),
    pooled over all periods and both servers.

Command line:  python fit.py [data_dir]   (default: ../data; writes sim/params.json)
"""
import json
import os
import sys

import numpy as np

PERIOD_LENGTH = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, 'history.jsonl')
    n_arr = np.zeros(N_PERIODS, dtype=float)
    n_days = np.zeros(N_PERIODS, dtype=int)
    services = []
    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f'period {p} outside 0..{N_PERIODS - 1}')
            n_arr[p] += len(rec['arrivals'])
            n_days[p] += 1
            services.extend(float(s) for s in rec['service'])

    missing = [p for p in range(N_PERIODS) if n_days[p] == 0]
    if missing:
        raise ValueError(f'no records for periods {missing}; cannot estimate their rates')

    lam = n_arr / (PERIOD_LENGTH * n_days)

    x = np.asarray(services, dtype=float)
    if x.size == 0 or np.any(x <= 0):
        raise ValueError('need at least one positive service requirement')
    log_x = np.log(x)
    mu = float(log_x.mean())            # MLE of mu
    sigma = float(log_x.std(ddof=0))    # MLE of sigma

    return {
        'lambda': [float(v) for v in lam],          # customers per minute, p = 0..15
        'mu': mu,                                   # lognormal location (ln minutes)
        'sigma': sigma,                             # lognormal scale
        'n_days_per_period': [int(v) for v in n_days],
        'n_service_requirements': int(x.size),
        'arrival_model': 'Poisson, rate lambda_p per period p',
        'service_model': 'lognormal: X = exp(mu + sigma Z)',
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as fh:
        json.dump(params, fh, indent=2)
    print(json.dumps(params, indent=2))
