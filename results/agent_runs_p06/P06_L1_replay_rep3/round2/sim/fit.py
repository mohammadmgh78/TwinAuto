"""Estimate the input models of the call-centre simulator.

Input models (from the System description, *Input models*):
  * Arrivals: independent Poisson processes for Premium and Standard calls with a
    piecewise-constant rate over the 16 half-hour periods. The maximum-likelihood
    rate for type T and period p is (number of T arrivals in period p, summed over
    all days) / (number of days * 30 minutes).
  * Service requirements: one lognormal distribution, X = exp(mu + sigma Z), fitted
    by maximum likelihood on all recorded requirements pooled over periods, types
    and agents: mu = mean of log X, sigma = standard deviation of log X (MLE, ddof=0).

Only history.jsonl is used (arrival times and service requirements).
events.csv is not read.

Usage:
    python sim/fit.py [data_dir]     # writes sim/params.json
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    rows = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)
    if not rows:
        raise ValueError('history.jsonl is empty')

    days = {int(r['day']) for r in rows}
    n_days = len(days)

    count_p = np.zeros(N_PERIODS)
    count_s = np.zeros(N_PERIODS)
    services = []
    for r in rows:
        p = int(r['period'])
        if not 0 <= p < N_PERIODS:
            raise ValueError('period out of range: %r' % p)
        count_p[p] += len(r.get('arrivals_premium') or [])
        count_s[p] += len(r.get('arrivals_standard') or [])
        services.extend(float(x) for x in (r.get('service') or []))

    exposure = n_days * PERIOD_LEN  # total minutes of each period over all days
    lam_p = count_p / exposure
    lam_s = count_s / exposure

    services = np.asarray(services, dtype=float)
    if services.size == 0 or np.any(services <= 0):
        raise ValueError('service requirements must be positive to fit a lognormal')
    logs = np.log(services)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))

    return {
        'n_days': n_days,
        'period_length': PERIOD_LEN,
        'lambda_P': [float(x) for x in lam_p],
        'lambda_S': [float(x) for x in lam_s],
        'mu': mu,
        'sigma': sigma,
        'n_service': int(services.size),
    }


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out)
    print(json.dumps(params, indent=2))


if __name__ == '__main__':
    main(sys.argv)
