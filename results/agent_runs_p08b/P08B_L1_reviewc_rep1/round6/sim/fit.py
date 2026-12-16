"""Estimate the input models of the call-centre simulation from a data folder.

Input models (System description, *Input models*):
  - Arrivals: Poisson process per class and half-hour period, rate lambda_{c,p} =
    calls of class c in period p / (days * 30).
  - Service requirements: lognormal, mu and sigma (divisor n) of ln(service).
"""
import json
import os
import sys
from collections import Counter

import numpy as np

_PERIOD_MINUTES = 30.0  # half-hour periods
_N_PERIODS = 16  # half-hour periods per day


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), 'history.jsonl')

    days = set()
    calls = Counter()
    services = []

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec['day'])
            for a in rec.get('arrivals', []):
                calls[(a['cls'], int(rec['period']))] += 1
            for s in rec.get('starts', []):
                services.append(float(s['service']))

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days found in ' + path)
    if not services:
        raise ValueError('no service requirements found in history.jsonl under ' + str(data_dir))

    period_minutes = n_days * _PERIOD_MINUTES
    log_s = np.log(np.asarray(services, dtype=float))

    return {
        # lambda_P[p], lambda_S[p] for period p = 0..15, in calls per minute
        'lambda_P': [float(calls[('P', p)]) / period_minutes for p in range(_N_PERIODS)],
        'lambda_S': [float(calls[('S', p)]) / period_minutes for p in range(_N_PERIODS)],
        'mu': float(np.mean(log_s)),
        'sigma': float(np.std(log_s, ddof=0)),
        'n_days': int(n_days),
        'n_calls': {c: int(sum(v for (cc, _), v in calls.items() if cc == c)) for c in ('P', 'S')},
        'n_service': int(len(services)),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
