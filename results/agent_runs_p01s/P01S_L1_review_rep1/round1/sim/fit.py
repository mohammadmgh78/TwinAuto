"""Estimate the input models of the help desk simulator.

Input models (CLAUDE.md, System description, *Input models*):
  1. Arrivals: Poisson with one rate per period p (0..15),
     lambda_p = (arrivals in period p over all days, incl. balkers) / (30 * number of distinct days).
  2. Service requirements: lognormal, S = exp(mu + sigma Z), with mu and sigma the sample mean and
     population standard deviation (ddof = 0) of ln(S) over every service value in the data.

Only history.jsonl is used. events.csv is not read.
"""
import json
import math
import os

import numpy as np

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    days = set()
    arrival_counts = [0] * N_PERIODS
    log_service = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec['day'])
            p = int(rec['period'])
            arrival_counts[p] += len(rec.get('arrivals') or [])
            for s in rec.get('service') or []:
                log_service.append(math.log(float(s)))

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no periods found in %s' % path)

    arrival_rate = [arrival_counts[p] / (PERIOD_MINUTES * n_days) for p in range(N_PERIODS)]

    ls = np.asarray(log_service, dtype=float)
    if ls.size == 0:
        raise ValueError('no service values found in %s' % path)
    mu = float(ls.mean())
    sigma = float(ls.std(ddof=0))

    return {
        'arrival_rate': arrival_rate,        # lambda_p per minute, p = 0..15
        'mu': mu,                            # lognormal location of service requirements
        'sigma': sigma,                      # lognormal scale of service requirements
        'n_days': n_days,                    # diagnostics
        'n_service_values': int(ls.size),    # diagnostics
        'arrival_counts': arrival_counts,    # diagnostics
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, '..', 'data'))
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
