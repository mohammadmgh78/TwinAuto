"""Estimate the input models of the clinic simulation from history data.

Input models (from the System description):
  1. Arrivals: Poisson, one rate per 30-minute period (per minute).
  2. Class: Bernoulli, p = share of urgent patients.
  3. Triage service: lognormal, fitted to all triage service times.
  4. Consultation service: lognormal, fitted to all consultation service times.
"""
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _lognormal_mle(values):
    """MLE of the lognormal parameters: mean and std of the log values."""
    x = np.asarray(values, dtype=float)
    x = x[x > 0]
    lx = np.log(x)
    return {'mu': float(lx.mean()), 'sigma': float(lx.std())}


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    days = {r['day'] for r in rows}
    n_days = len(days)

    arrivals_per_period = np.zeros(N_PERIODS)
    n_arrivals = 0
    n_urgent = 0
    triage_times = []
    consult_times = []
    for r in rows:
        p = int(r['period'])
        arr = r.get('arrivals', [])
        arrivals_per_period[p] += len(arr)
        for a in arr:
            n_arrivals += 1
            if a['cls'] == 'U':
                n_urgent += 1
        # Service times: the `service` field of each `starts` entry at the given server.
        for s in r.get('starts', []) or []:
            server = int(s['server'])
            if server == 1:
                triage_times.append(float(s['service']))
            elif server in (2, 3):
                consult_times.append(float(s['service']))

    # Rate per minute in each period: arrivals per period divided by total minutes observed.
    arrival_rate = (arrivals_per_period / (n_days * PERIOD_MINUTES)).tolist()

    p_urgent = n_urgent / n_arrivals if n_arrivals > 0 else 0.0

    return {
        'arrival_rate': [float(v) for v in arrival_rate],
        'p_urgent': float(p_urgent),
        'triage': _lognormal_mle(triage_times),
        'consult': _lognormal_mle(consult_times),
        'n_days': n_days,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('saved', out_path)
