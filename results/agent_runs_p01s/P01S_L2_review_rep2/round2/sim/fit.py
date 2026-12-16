"""Estimate the input models of the help desk simulator from recorded data.

Input models (CLAUDE.md, System description, Input models):
  1. Arrivals: Poisson process with a piecewise-constant rate over the 16
     periods of the day. Rate of period p = (arrivals in period p over all days)
     / (number of days * 30 minutes), i.e. the maximum-likelihood estimate.
     Arrivals include customers who balk.
  2. Service requirements: lognormal. mu and sigma are the mean and (maximum-
     likelihood, ddof=0) standard deviation of the log of all recorded service
     requirements.

Only data/history.jsonl is used (arrivals and service fields). The event log is
not needed for these estimates and is not read.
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

    n_arr = [0] * N_PERIODS      # arrivals (including balkers) per period
    n_rec = [0] * N_PERIODS      # number of days observed per period
    service = []                 # all recorded service requirements

    for r in rows:
        p = int(r['period'])
        n_arr[p] += len(r['arrivals'])
        n_rec[p] += 1
        service.extend(float(x) for x in r['service'])

    arrival_rate = []
    for p in range(N_PERIODS):
        if n_rec[p] == 0:
            raise ValueError(f'no records for period {p} in {data_dir}')
        arrival_rate.append(float(n_arr[p] / (n_rec[p] * PERIOD_LEN)))

    service = np.asarray(service, dtype=float)
    if service.size < 2:
        raise ValueError('need at least two service requirements to fit the lognormal')
    if np.any(service <= 0):
        raise ValueError('service requirements must be positive to fit a lognormal')
    logs = np.log(service)

    return {
        'arrival_model': 'poisson_piecewise_constant',
        'arrival_rate': arrival_rate,          # arrivals per minute, index = period
        'arrival_rate_units': 'per_minute',
        'service_model': 'lognormal',
        'service_log_mean': float(np.mean(logs)),
        'service_log_sd': float(np.std(logs, ddof=0)),
        'n_days': int(max(n_rec)),
        'n_service_observations': int(service.size),
        'n_arrival_observations': int(sum(n_arr)),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f'wrote {out_path}')
