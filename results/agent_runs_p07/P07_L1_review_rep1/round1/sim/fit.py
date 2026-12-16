"""Estimate the input models of the call-centre simulator (see CLAUDE.md).

Input models estimated:
  * Arrivals: per type and per period p (0..15), a homogeneous Poisson rate
    = number of arrivals of that type in period p across all observed days
      / total observed minutes of period p (30 min per observed period).
  * Service requirements: one lognormal distribution for all customers,
    maximum-likelihood fit of mu and sigma (mean and std of log service time,
    population std, i.e. the MLE).
"""
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Return a JSON-serializable dict of parameters.
    """
    hist_path = os.path.join(data_dir, 'history.jsonl')
    n_p = [0] * N_PERIODS
    n_s = [0] * N_PERIODS
    minutes = [0.0] * N_PERIODS
    services = []
    n_lines = 0

    with open(hist_path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            n_lines += 1
            p = int(rec['period'])
            n_p[p] += len(rec.get('arrivals_premium') or [])
            n_s[p] += len(rec.get('arrivals_standard') or [])
            minutes[p] += PERIOD_MINUTES
            services.extend(float(x) for x in (rec.get('service') or []))

    rate_p = [n_p[p] / minutes[p] if minutes[p] > 0 else 0.0 for p in range(N_PERIODS)]
    rate_s = [n_s[p] / minutes[p] if minutes[p] > 0 else 0.0 for p in range(N_PERIODS)]

    if not services:
        raise ValueError('no service requirements found in ' + hist_path)
    logs = np.log(np.asarray(services, dtype=float))
    mu = float(np.mean(logs))
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))  # MLE (ddof = 0)

    return {
        'arrival_rate': {
            'premium': rate_p,
            'standard': rate_s,
            'units': 'customers per minute, per period 0..15',
        },
        'service': {
            'family': 'lognormal',
            'mu': mu,
            'sigma': sigma,
            'units': 'minutes; mu and sigma of log(service time)',
        },
        'observed': {
            'periods': n_lines,
            'customers_started': len(services),
            'minutes_per_period': minutes,
            'arrivals_premium': n_p,
            'arrivals_standard': n_s,
        },
    }


if __name__ == '__main__':
    import sys

    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out_path)
