"""Estimate the input models of the help desk from a data folder.

Input models (CLAUDE.md, System description, "Input models"):
  1. Arrivals: homogeneous Poisson process, one constant rate per period.
     lambda_p = (arrivals in period p over all days, incl. balkers) / (minutes observed in period p).
  2. Service: lognormal S = exp(mu + sigma*Z), one (mu, sigma) for all periods, days and servers,
     fitted by maximum likelihood (mean and population std of log(service)) on all recorded
     service requirements.

Only history.jsonl is read. events.csv is not used.
"""
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_LENGTH = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, 'history.jsonl')

    arrival_count = np.zeros(N_PERIODS)
    minutes_observed = np.zeros(N_PERIODS)
    records_per_period = np.zeros(N_PERIODS, dtype=int)
    services = []

    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            arrival_count[p] += len(rec.get('arrivals') or [])
            minutes_observed[p] += PERIOD_LENGTH
            records_per_period[p] += 1
            services.extend(float(x) for x in (rec.get('service') or []))

    if np.any(minutes_observed == 0):
        missing = [p for p in range(N_PERIODS) if minutes_observed[p] == 0]
        raise ValueError(f'no history records for periods {missing}; cannot estimate their arrival rate')

    rate = arrival_count / minutes_observed  # customers per minute

    s = np.asarray(services, dtype=float)
    if s.size < 2:
        raise ValueError('not enough service records to fit the lognormal')
    if np.any(s <= 0):
        raise ValueError('non-positive service requirement in history')
    log_s = np.log(s)
    mu = float(np.mean(log_s))            # MLE of mu
    sigma = float(np.sqrt(np.mean((log_s - mu) ** 2)))  # MLE of sigma (ddof = 0)

    return {
        'arrival_rate': [float(x) for x in rate],          # lambda_p per minute, p = 0..15
        'mu': mu,
        'sigma': sigma,
        'period_length': PERIOD_LENGTH,
        'arrival_counts': [int(x) for x in arrival_count],
        'records_per_period': [int(x) for x in records_per_period],
        'n_service_records': int(s.size),
    }


if __name__ == '__main__':
    import sys

    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f'wrote {out}')
