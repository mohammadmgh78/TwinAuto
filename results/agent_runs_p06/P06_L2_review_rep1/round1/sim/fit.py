"""Estimate the input models of the call-centre simulator.

Input models (from the System description, 'Input models'):
  1. Premium arrivals: Poisson, rate lambda_P[p] per minute in each half-hour
     period p, fitted by maximum likelihood:
         lambda_P[p] = (total Premium arrivals in period p) / (n_days * 30)
  2. Standard arrivals: same structure, lambda_S[p].
  3. Service requirements: exponential with one rate mu (per minute), fitted by
         mu = (number of recorded service requirements) / (their sum).
  4. Remaining service of customers in service at a window start: exponential
     with rate mu (handled in simulator.py, no fitting needed).
"""

import json
import os
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, 'history.jsonl')

    days = set()
    n_arr_p = [0] * N_PERIODS
    n_arr_s = [0] * N_PERIODS
    n_service = 0
    sum_service = 0.0

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            days.add(rec['day'])
            n_arr_p[p] += len(rec.get('arrivals_premium') or [])
            n_arr_s[p] += len(rec.get('arrivals_standard') or [])
            svc = rec.get('service') or []
            n_service += len(svc)
            sum_service += sum(float(x) for x in svc)

    n_days = len(days)
    if n_days == 0:
        raise ValueError(f'no days found in {path}')
    if n_service == 0 or sum_service <= 0:
        raise ValueError(f'no service requirements found in {path}')

    lambda_p = [n / (n_days * PERIOD_MINUTES) for n in n_arr_p]
    lambda_s = [n / (n_days * PERIOD_MINUTES) for n in n_arr_s]
    mu = n_service / sum_service

    return {
        'lambda_P': [float(x) for x in lambda_p],
        'lambda_S': [float(x) for x in lambda_s],
        'mu': float(mu),
        'n_days': int(n_days),
        'period_minutes': PERIOD_MINUTES,
        'n_periods': N_PERIODS,
        'counts': {
            'premium_arrivals_per_period': [int(x) for x in n_arr_p],
            'standard_arrivals_per_period': [int(x) for x in n_arr_s],
            'n_service': int(n_service),
            'sum_service_minutes': float(sum_service),
        },
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f"Wrote {os.path.join(here, 'params.json')}")
    print(f"days={params['n_days']} mu={params['mu']:.6f}")
