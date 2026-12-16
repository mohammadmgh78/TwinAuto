"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (from the System description, *Input models*):
  * Arrivals: Poisson process, one constant rate per half-hour period p
    (calls per minute). MLE: arrivals recorded in period p over all days
    divided by the observed minutes of period p (30 min per day).
  * Service requirements: lognormal. MLE of mu and sigma of ln X, pooled
    over all three agents and all days.

Only history.jsonl is read. events.csv is not used.
"""

import json
import math
import os
import sys

PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    arrival_counts = {}   # period -> number of arrivals recorded in that period
    records_per_period = {}  # period -> number of (day, period) records
    log_service = []      # ln of every service requirement, all agents, all days
    n_days = set()

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            n_days.add(rec.get('day'))
            arrival_counts[p] = arrival_counts.get(p, 0) + len(rec.get('arrivals', []))
            records_per_period[p] = records_per_period.get(p, 0) + 1
            service = rec.get('service', {}) or {}
            for key in ('1', '2', '3'):
                for x in service.get(key, []) or []:
                    x = float(x)
                    if x > 0:
                        log_service.append(math.log(x))

    n_periods = max(records_per_period) + 1 if records_per_period else 0
    rates = []
    for p in range(n_periods):
        exposure = records_per_period.get(p, 0) * PERIOD_MINUTES
        if exposure > 0:
            rates.append(arrival_counts.get(p, 0) / exposure)
        else:
            rates.append(0.0)

    n = len(log_service)
    if n < 2:
        raise ValueError('need at least two service requirements to fit the lognormal')
    mu = sum(log_service) / n
    sigma = math.sqrt(sum((v - mu) ** 2 for v in log_service) / n)  # MLE (ddof=0)

    return {
        'period_minutes': PERIOD_MINUTES,
        'n_periods': n_periods,
        'arrival_rates': [float(r) for r in rates],   # calls per minute, period 0..n-1
        'arrival_counts': [int(arrival_counts.get(p, 0)) for p in range(n_periods)],
        'arrival_records': [int(records_per_period.get(p, 0)) for p in range(n_periods)],
        'service': {
            'family': 'lognormal',
            'mu': float(mu),
            'sigma': float(sigma),
            'n': int(n),
        },
    }


def _main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out)
    print('mu =', params['service']['mu'], 'sigma =', params['service']['sigma'],
          'n =', params['service']['n'])


if __name__ == '__main__':
    _main(sys.argv)
