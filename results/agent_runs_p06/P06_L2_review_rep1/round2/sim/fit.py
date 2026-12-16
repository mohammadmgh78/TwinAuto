"""Estimate the input models of the call-centre simulator.

Input models (from the System description, 'Input models'):
  1. Premium arrivals: Poisson, rate lambda_P[p] per minute in each half-hour
     period p, fitted by maximum likelihood:
         lambda_P[p] = (total Premium arrivals in period p) / (n_days * 30)
  2. Standard arrivals: same structure, lambda_S[p].
  3. Service requirements: lognormal. With X the requirement in minutes, ln X ~ N(mu_ln, sigma_ln^2).
     Maximum likelihood on the logs of all recorded requirements (both types):
         mu_ln    = mean of ln X
         sigma_ln = sqrt(mean of (ln X - mu_ln)^2)   (divisor n)
  4. Remaining service of customers in service at a window start: handled in
     simulator.py (conditional lognormal draw), no fitting needed.
"""

import json
import math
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
    logs = []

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
            for x in rec.get('service') or []:
                x = float(x)
                if x <= 0:
                    raise ValueError(f'non-positive service requirement {x} in {path}')
                logs.append(math.log(x))

    n_days = len(days)
    if n_days == 0:
        raise ValueError(f'no days found in {path}')
    n_service = len(logs)
    if n_service == 0:
        raise ValueError(f'no service requirements found in {path}')

    lambda_p = [n / (n_days * PERIOD_MINUTES) for n in n_arr_p]
    lambda_s = [n / (n_days * PERIOD_MINUTES) for n in n_arr_s]

    mu_ln = sum(logs) / n_service
    sigma_ln = math.sqrt(sum((v - mu_ln) ** 2 for v in logs) / n_service)

    return {
        'lambda_P': [float(x) for x in lambda_p],
        'lambda_S': [float(x) for x in lambda_s],
        'mu_ln': float(mu_ln),
        'sigma_ln': float(sigma_ln),
        'n_days': int(n_days),
        'period_minutes': PERIOD_MINUTES,
        'n_periods': N_PERIODS,
        'counts': {
            'premium_arrivals_per_period': [int(x) for x in n_arr_p],
            'standard_arrivals_per_period': [int(x) for x in n_arr_s],
            'n_service': int(n_service),
        },
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f"Wrote {os.path.join(here, 'params.json')}")
    print(f"days={params['n_days']} mu_ln={params['mu_ln']:.6f} sigma_ln={params['sigma_ln']:.6f}")
