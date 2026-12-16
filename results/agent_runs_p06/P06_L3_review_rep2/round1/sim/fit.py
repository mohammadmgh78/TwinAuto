"""Estimate the input models of the call-centre simulator.

Input models (CLAUDE.md, System description, "Input models"):
  1. Arrivals of each type: homogeneous Poisson, one rate per (type, period).
     MLE: arrivals of that type in period p over all days / (days * 30 minutes).
  2. Service requirements: exponential with one rate mu.
     MLE: number of service requirements / their total sum.

Only the arrival times and service requirements of history.jsonl are used.
"""

import json
import os
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    days_in_period = [0] * N_PERIODS             # number of days each period appears on
    counts = {'P': [0] * N_PERIODS, 'S': [0] * N_PERIODS}
    n_service = 0
    sum_service = 0.0

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f'period out of range: {p}')
            days_in_period[p] += 1
            counts['P'][p] += len(rec.get('arrivals_premium') or [])
            counts['S'][p] += len(rec.get('arrivals_standard') or [])
            for x in rec.get('service') or []:
                n_service += 1
                sum_service += float(x)

    if n_service == 0 or sum_service <= 0:
        raise ValueError('no service requirements found; cannot fit mu')

    # MLE of a homogeneous Poisson rate: count / exposure minutes.
    arrival_rate = {}
    for cls in ('P', 'S'):
        arrival_rate[cls] = [
            counts[cls][p] / (days_in_period[p] * PERIOD_MINUTES) if days_in_period[p] > 0 else 0.0
            for p in range(N_PERIODS)
        ]

    # MLE of an exponential rate: n / sum.
    service_rate = n_service / sum_service

    return {
        'arrival_rate': arrival_rate,          # arrivals per minute, [period 0..15]
        'service_rate': service_rate,          # per minute
        'period_minutes': PERIOD_MINUTES,
        'days_per_period': days_in_period,
        'arrival_counts': counts,
        'n_service': n_service,
    }


if __name__ == '__main__':
    # Usage: python fit.py <data_dir>   -> writes sim/params.json
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    params = fit(data_dir)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out)
