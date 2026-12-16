"""Estimate the input models of the help desk simulation from a data folder.

Input models (System description, *Input models*):
  - Arrivals: Poisson process with one constant rate lambda_p (calls per minute)
    for each half-hour period p = 0..15, the same on every day, fitted by maximum
    likelihood: lambda_p = (arrivals in period p over all days) / (30 * number of days).
  - Service requirements: lognormal, one distribution for all agents and periods,
    fitted by maximum likelihood to all service requirements: mean and standard
    deviation (ddof=0) of the logarithm of the service requirement.
"""
import json
import os
import sys

import numpy as np

PERIOD_MINUTES = 30.0
N_PERIODS = 16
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


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    n_arrivals = 0
    observed_minutes = 0.0
    arrivals_by_period = [0] * N_PERIODS
    days = set()
    service = []
    for row in rows:
        # One line per 30-minute period, so each line contributes 30 minutes of observation.
        observed_minutes += PERIOD_MINUTES
        n_arrivals += len(row.get('arrivals', []))
        days.add(row.get('day'))
        arrivals_by_period[int(row['period'])] += len(row.get('arrivals', []))
        svc_row = row.get('service') or {}
        for s in SERVERS:
            service.extend(float(x) for x in svc_row.get(s, []))

    service = np.asarray(service, dtype=float)
    positive = service[service > 0]
    if positive.size == 0:
        raise ValueError('no positive service requirements in data')

    # Lognormal MLE: mean and standard deviation (ddof=0) of log(service).
    logs = np.log(positive)
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))

    # Poisson MLE for each period's constant rate: arrivals in period p over all days,
    # divided by the observed minutes of period p (30 minutes per day).
    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days in data')
    arrival_rates = [float(n) / (PERIOD_MINUTES * n_days) for n in arrivals_by_period]

    return {
        'arrival_rates': arrival_rates,  # index p = period 0..15, calls per minute
        'arrival_rate_unit': 'calls per minute',
        'service_family': 'lognormal',
        'service_mu': mu,
        'service_sigma': sigma,
        'n_arrivals': int(n_arrivals),
        'observed_minutes': float(observed_minutes),
        'n_service': int(service.size),
        'n_zero_service_excluded_from_log_fit': int(service.size - positive.size),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
