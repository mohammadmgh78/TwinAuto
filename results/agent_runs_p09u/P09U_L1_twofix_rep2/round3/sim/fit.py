"""Estimate the input models of the help desk simulation from a data folder.

Input models (System description, *Input models*):
  - Arrivals: Poisson process with one constant rate lambda (calls per minute),
    fitted by maximum likelihood: lambda = (number of arrivals) / (observed minutes).
  - Service requirements: two lognormal distributions, the same for all periods:
      group A (servers 1 and 2) and group B (server 3), each fitted by maximum
      likelihood to the service requirements of the callers started on those
      servers (`starts`, field `service`): mean and standard deviation (ddof=0)
      of the logarithm of the service requirement.
"""
import json
import os
import sys

import numpy as np

PERIOD_MINUTES = 30.0
SERVERS = ('1', '2', '3')


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _lognormal_mle(values, label):
    """Lognormal MLE: mean and standard deviation (ddof=0) of log(service)."""
    arr = np.asarray(values, dtype=float)
    positive = arr[arr > 0]
    if positive.size == 0:
        raise ValueError(f'no positive service requirements in data for group {label}')
    logs = np.log(positive)
    return float(logs.mean()), float(logs.std(ddof=0)), int(arr.size), int(arr.size - positive.size)


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    n_arrivals = 0
    observed_minutes = 0.0
    service_A = []  # callers started on server 1 or 2
    service_B = []  # callers started on server 3
    for row in rows:
        # One line per 30-minute period, so each line contributes 30 minutes of observation.
        observed_minutes += PERIOD_MINUTES
        n_arrivals += len(row.get('arrivals', []))
        for st in row.get('starts', []):
            x = float(st['service'])
            if int(st['server']) == 3:
                service_B.append(x)
            else:
                service_A.append(x)

    mu_A, sigma_A, n_A, n_zero_A = _lognormal_mle(service_A, 'A (servers 1 and 2)')
    mu_B, sigma_B, n_B, n_zero_B = _lognormal_mle(service_B, 'B (server 3)')

    # Poisson MLE for a constant rate: arrivals per observed minute.
    rate = n_arrivals / observed_minutes

    return {
        'arrival_rate': float(rate),
        'arrival_rate_unit': 'calls per minute',
        'service_family': 'lognormal',
        'service_mu_A': mu_A,
        'service_sigma_A': sigma_A,
        'service_mu_B': mu_B,
        'service_sigma_B': sigma_B,
        'n_arrivals': int(n_arrivals),
        'observed_minutes': float(observed_minutes),
        'n_service_A': n_A,
        'n_service_B': n_B,
        'n_zero_service_excluded_from_log_fit_A': n_zero_A,
        'n_zero_service_excluded_from_log_fit_B': n_zero_B,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
