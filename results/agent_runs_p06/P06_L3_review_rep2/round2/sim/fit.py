"""Estimate the input models of the call-centre simulator.

Input models (CLAUDE.md, System description, "Input models"):
  1. Arrivals of each type: homogeneous Poisson, one rate per (type, period).
     MLE: arrivals of that type in period p over all days / (days * 30 minutes).
  2. Service requirements: lognormal(m, s), ln X ~ Normal(m, s).
     MLE: m = mean of ln X, s = standard deviation of ln X (divisor n).

Only the arrival times and service requirements of history.jsonl are used.
"""

import json
import math
import os
import statistics
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    days_in_period = [0] * N_PERIODS             # number of days each period appears on
    counts = {'P': [0] * N_PERIODS, 'S': [0] * N_PERIODS}
    log_service = []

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
                x = float(x)
                if x <= 0:
                    raise ValueError(f'non-positive service requirement: {x}')
                log_service.append(math.log(x))

    if len(log_service) < 2:
        raise ValueError('not enough service requirements to fit a lognormal')

    # MLE of a homogeneous Poisson rate: count / exposure minutes.
    arrival_rate = {}
    for cls in ('P', 'S'):
        arrival_rate[cls] = [
            counts[cls][p] / (days_in_period[p] * PERIOD_MINUTES) if days_in_period[p] > 0 else 0.0
            for p in range(N_PERIODS)
        ]

    # Lognormal MLE: mean and (divisor-n) standard deviation of ln X.
    m = statistics.fmean(log_service)
    s = statistics.pstdev(log_service)

    return {
        'arrival_rate': arrival_rate,          # arrivals per minute, [period 0..15]
        'service': {'m': m, 's': s},           # lognormal parameters of ln(minutes)
        'period_minutes': PERIOD_MINUTES,
        'days_per_period': days_in_period,
        'arrival_counts': counts,
        'n_service': len(log_service),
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
