"""Estimate the input models of the call-centre simulator from history data.

Input models (from the System description, *Input models*):
  1. Arrivals: independent Poisson processes per type (P, S) with a rate per
     half-hour period p (0..15):
         lambda(type, p) = arrivals of that type in period p, summed over all
                           days / (number of days * 30)
  2. Service requirement: lognormal, X = exp(mu + sigma * Z), one (mu, sigma)
     for all customers:
         mu    = mean of ln(s)
         sigma = std of ln(s) with divisor n
     over all service requirements s in the `service` lists of the data.

Only history.jsonl is used. The event log is not read.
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
    if not rows:
        raise ValueError('history.jsonl contains no rows')

    days = {int(r['day']) for r in rows}
    n_days = len(days)

    counts = {'P': np.zeros(N_PERIODS), 'S': np.zeros(N_PERIODS)}
    services = []
    for r in rows:
        p = int(r['period'])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f'period out of range: {p}')
        counts['P'][p] += len(r.get('arrivals_premium') or [])
        counts['S'][p] += len(r.get('arrivals_standard') or [])
        services.extend(float(x) for x in (r.get('service') or []))

    if not services:
        raise ValueError('no service requirements found')
    s = np.asarray(services, dtype=float)
    if np.any(s <= 0):
        raise ValueError('service requirements must be positive for a lognormal fit')

    arrival_rate = {
        k: [float(counts[k][p] / (n_days * PERIOD_LEN)) for p in range(N_PERIODS)]
        for k in ('P', 'S')
    }

    logs = np.log(s)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        'units': 'minutes; arrival rates in arrivals per minute',
        'n_days': n_days,
        'arrival_rate': arrival_rate,
        'service': {'family': 'lognormal', 'mu': mu, 'sigma': sigma},
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f'wrote {out}')
