"""Input-model fitting for the call-centre simulator.

Implements the 'Input models' section of CLAUDE.md:
  1. Arrivals: Poisson, one rate per period of the day and per type.
     lambda[X][k] = (arrivals of type X in period k, all days) / (30 * days containing period k)
  2. Service requirements: lognormal, no shift, same for all periods and types.
     mu, sigma = mean and std (divisor n) of ln(service requirement), both types pooled.

Only the arrival times and service requirements of history.jsonl are used.
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(path):
    rows = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir):
    """Estimate the input models from the files in data_dir (same format as data/).

    Returns a JSON-serializable dict:
      {'arrival_rate': {'P': [16 rates], 'S': [16 rates]},   # calls per minute
       'service': {'family': 'lognormal', 'mu': ..., 'sigma': ...},
       'n_days': ..., 'n_service': ...}
    """
    rows = _read_history(os.path.join(data_dir, 'history.jsonl'))

    counts = {'P': np.zeros(N_PERIODS), 'S': np.zeros(N_PERIODS)}
    days_with_period = [set() for _ in range(N_PERIODS)]
    all_days = set()
    services = []

    for r in rows:
        k = int(r['period'])
        if not 0 <= k < N_PERIODS:
            raise ValueError(f'period out of range: {k}')
        days_with_period[k].add(r['day'])
        all_days.add(r['day'])
        counts['P'][k] += len(r['arrivals_premium'])
        counts['S'][k] += len(r['arrivals_standard'])
        services.extend(float(x) for x in r['service'])

    rates = {}
    for X in ('P', 'S'):
        rr = []
        for k in range(N_PERIODS):
            n_days_k = len(days_with_period[k])
            rr.append(float(counts[X][k] / (PERIOD_MINUTES * n_days_k)) if n_days_k > 0 else 0.0)
        rates[X] = rr

    s = np.asarray(services, dtype=float)
    if s.size == 0:
        raise ValueError('no service requirements found in history.jsonl')
    if np.any(s <= 0):
        raise ValueError('non-positive service requirement: lognormal fit undefined')
    ln_s = np.log(s)
    mu = float(ln_s.mean())
    sigma = float(ln_s.std(ddof=0))

    return {
        'arrival_rate': rates,
        'service': {'family': 'lognormal', 'mu': mu, 'sigma': sigma},
        'n_days': len(all_days),
        'n_service': int(s.size),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f'wrote {out}')
