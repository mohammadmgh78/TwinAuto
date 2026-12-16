"""Estimate the input models of the call-centre simulator.

Input models (from the System description, *Input models*):
  1. Arrivals: two independent Poisson processes (Premium, Standard), one rate per
     type and per 30-minute period of the day, in calls per minute:
         rate = (calls of that type in that period, summed over all days) / (n_days * 30)
  2. Service requirements: lognormal, one distribution shared by everything. Its
     parameters are the mean and standard deviation of ln(requirement), fitted by
     maximum likelihood (sample mean and population std of the logs).

The estimates use only the recorded inputs in history.jsonl (arrival times and
service requirements). The event log is not used.

Usage:
    python sim/fit.py [data_dir]      # writes sim/params.json
"""
import json
import math
import os
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    records = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    records = _read_history(data_dir)
    if not records:
        raise ValueError('history.jsonl has no records')

    days = sorted({int(r['day']) for r in records})
    n_days = len(days)

    counts = {'P': [0] * N_PERIODS, 'S': [0] * N_PERIODS}
    services = []
    for r in records:
        p = int(r['period'])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f'period out of range: {p}')
        counts['P'][p] += len(r.get('arrivals_premium') or [])
        counts['S'][p] += len(r.get('arrivals_standard') or [])
        for s in r.get('service') or []:
            services.append(float(s))

    exposure = n_days * PERIOD_MINUTES  # minutes of observation per period
    arrival_rate = {
        cls: [counts[cls][p] / exposure for p in range(N_PERIODS)]
        for cls in ('P', 'S')
    }

    if not services or any(s <= 0 for s in services):
        raise ValueError('service requirements must be non-empty and positive')
    logs = [math.log(s) for s in services]
    n = len(logs)
    mu_log = sum(logs) / n                                   # MLE of mean of ln T
    sigma_log = math.sqrt(sum((x - mu_log) ** 2 for x in logs) / n)  # MLE (population SD)
    if sigma_log <= 0:
        raise ValueError('degenerate service distribution (sigma_log = 0)')

    return {
        'period_minutes': PERIOD_MINUTES,
        'n_days': n_days,
        'arrival_rate': arrival_rate,        # calls per minute, [period 0..15]
        'service_dist': 'lognormal',
        'service_mu_log': mu_log,            # mean of ln(service requirement)
        'service_sigma_log': sigma_log,      # SD of ln(service requirement)
        'n_service': n,
        'counts': {
            'P': counts['P'],
            'S': counts['S'],
        },
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', os.path.join(here, 'params.json'))
    print('n_days', params['n_days'],
          'mu_log', params['service_mu_log'], 'sigma_log', params['service_sigma_log'])
