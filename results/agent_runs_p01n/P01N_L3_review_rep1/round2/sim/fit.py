"""Estimate the input models of the help-desk simulator from history data.

Input models (System description, section "Input models"):
  1. Arrivals: Poisson process, one rate per half-hour period p = 0..15 (per minute),
     rate_p = (arrivals in period p over all days) / (minutes observed in period p over all days).
  2. Service requirements (both servers): lognormal. ln(requirement) ~ Normal(m, s).
     m = mean of the logarithms, s = standard deviation of the logarithms with divisor n
     (maximum-likelihood estimates), pooled over all periods, days and servers.
"""
import json
import math
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
PERIOD_MINUTES = 30.0
N_PERIODS = 16


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    n_arrivals = [0] * N_PERIODS          # arrivals (incl. balkers) per period, all days
    day_periods = [set() for _ in range(N_PERIODS)]  # distinct days observed per period
    service = []                          # pooled service requirements, all periods

    for r in rows:
        p = int(r['period'])
        if not 0 <= p < N_PERIODS:
            raise ValueError('period out of range: %r' % (p,))
        n_arrivals[p] += len(r['arrivals'])
        day_periods[p].add(int(r['day']))
        service.extend(float(s) for s in r['service'])

    n_days = [len(s) for s in day_periods]
    for p in range(N_PERIODS):
        if n_days[p] == 0:
            raise ValueError('no history for period %d' % p)

    arrival_rate = [n_arrivals[p] / (n_days[p] * PERIOD_MINUTES) for p in range(N_PERIODS)]

    if not service:
        raise ValueError('no service requirements in history')
    if any(x <= 0 for x in service):
        raise ValueError('non-positive service requirement in history')

    logs = [math.log(x) for x in service]
    n = len(logs)
    m = sum(logs) / n                                   # MLE of the normal mean
    s = math.sqrt(sum((v - m) ** 2 for v in logs) / n)  # MLE of the sd (divisor n)
    if s <= 0:
        raise ValueError('degenerate service requirements (s = 0)')

    return {
        'arrival_rate': arrival_rate,          # customers per minute, index = period
        'service_m': m,                        # mean of ln(service requirement), minutes
        'service_s': s,                        # sd of ln(service requirement)
        'counts': {
            'arrivals_per_period': n_arrivals,
            'days_per_period': n_days,
            'n_service': n,
        },
    }


if __name__ == '__main__':
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(_HERE, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out)
    print('service_m =', params['service_m'], ' service_s =', params['service_s'])
    print('arrival_rate =', [round(x, 4) for x in params['arrival_rate']])
