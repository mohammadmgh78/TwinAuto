"""Estimate the input models of the help desk simulation from a data folder.

Input models (from the System description, *Input models*):
  * Arrivals: Poisson, one rate per period p (0..15):
        lambda_p = N_p / (D * 30)
    N_p = number of arrival times in period p over all days (balked included),
    D   = number of days in the data.
  * Service: lognormal, one pair (mu, sigma) for both servers, every period
    and day: ln S ~ Normal(mu, sigma^2), fitted by maximum likelihood:
        mu    = mean of ln S_i
        sigma = std of ln S_i with divisor n

Run as a script to write sim/params.json for the data folder (default ../data).
"""
import json
import math
import os
import sys

PERIOD_LENGTH = 30.0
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
    days = sorted({int(r['day']) for r in rows})
    D = len(days)
    if D == 0:
        raise ValueError('no days found in history.jsonl')

    n_arr = [0] * N_PERIODS
    services = []
    for r in rows:
        p = int(r['period'])
        n_arr[p] += len(r['arrivals'])
        services.extend(float(s) for s in r['service'])

    lam = [n_arr[p] / (D * PERIOD_LENGTH) for p in range(N_PERIODS)]

    n_srv = len(services)
    if n_srv == 0 or any(s <= 0 for s in services):
        raise ValueError('no positive service values found')
    logs = [math.log(s) for s in services]
    mu = sum(logs) / n_srv
    sigma = math.sqrt(sum((x - mu) ** 2 for x in logs) / n_srv)  # divisor n

    return {
        'model': {
            'arrivals': 'Poisson, piecewise-constant rate per period',
            'service': 'Lognormal, ln S ~ Normal(mu, sigma^2), both servers',
        },
        'lambda': lam,                  # arrivals per minute, index = period
        'mu': mu,                       # mean of ln service (log scale)
        'sigma': sigma,                 # std of ln service, divisor n
        'n_days': D,
        'n_arrivals_by_period': n_arr,
        'n_service': n_srv,
    }


def _main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out)
    print('mu =', params['mu'], ' sigma =', params['sigma'], ' n_days =', params['n_days'])
    for p, l in enumerate(params['lambda']):
        print('period %2d  lambda = %.6f' % (p, l))


if __name__ == '__main__':
    _main(sys.argv)
