"""Estimate the input models of the help desk simulation from a data folder.

Input models (from the System description, *Input models*):
  * Arrivals: Poisson, one rate per period p (0..15):
        lambda_p = N_p / (D * 30)
    N_p = number of arrival times in period p over all days (balked included),
    D   = number of days in the data.
  * Service: Exp(mu) with one rate for both servers, every period and day:
        mu = n / sum(all service values).

Run as a script to write sim/params.json for the data folder (default ../data).
"""
import json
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
    total_srv = sum(services)
    if n_srv == 0 or total_srv <= 0:
        raise ValueError('no positive service values found')
    mu = n_srv / total_srv

    return {
        'model': {
            'arrivals': 'Poisson, piecewise-constant rate per period',
            'service': 'Exponential, single rate for both servers',
        },
        'lambda': lam,                  # arrivals per minute, index = period
        'mu': mu,                       # service rate per minute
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
    print('mu =', params['mu'], ' n_days =', params['n_days'])
    for p, l in enumerate(params['lambda']):
        print('period %2d  lambda = %.6f' % (p, l))


if __name__ == '__main__':
    _main(sys.argv)
