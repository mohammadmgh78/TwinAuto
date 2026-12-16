"""Estimate the input models of the call-centre simulator from history.jsonl.

Input models (see CLAUDE.md, System description, Input models):
  1. Premium and Standard arrivals: Poisson, one rate per type and period
     (ML estimate: arrivals / (number of days * 30 minutes)).
  2. Service requirements: lognormal(mu, sigma), ML estimates from the logs.

Only the arrival times and service requirements of history.jsonl are used.
"""

import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LENGTH = 30.0  # minutes


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), 'history.jsonl')

    days = set()
    counts = {'P': [0] * N_PERIODS, 'S': [0] * N_PERIODS}
    services = []

    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec['day'])
            p = int(rec['period'])
            counts['P'][p] += len(rec.get('arrivals_premium') or [])
            counts['S'][p] += len(rec.get('arrivals_standard') or [])
            services.extend(float(x) for x in (rec.get('service') or []))

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days found in %s' % path)
    if not services:
        raise ValueError('no service requirements found in %s' % path)

    exposure = n_days * PERIOD_LENGTH  # minutes of observation per period
    rate_P = [c / exposure for c in counts['P']]
    rate_S = [c / exposure for c in counts['S']]

    logs = np.log(np.asarray(services, dtype=float))
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        'rate_P': rate_P,          # calls per minute, periods 0..15
        'rate_S': rate_S,          # calls per minute, periods 0..15
        'mu': mu,                  # lognormal location of service requirement
        'sigma': sigma,            # lognormal scale of service requirement
        'n_days': n_days,
        'n_service': len(services),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, 'params.json')
    params = fit(data_dir)
    with open(out_path, 'w', encoding='utf-8') as fh:
        json.dump(params, fh, indent=2)
    print('wrote', out_path)
