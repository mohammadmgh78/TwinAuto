"""Estimate the input models of the help desk simulation from a data folder.

Input models (System description, *Input models*):
  - Arrivals: Poisson process with one constant rate lambda (calls per minute),
    fitted by maximum likelihood: lambda = (number of arrivals) / (observed minutes).
  - Service requirements: lognormal, two distributions, fitted by maximum likelihood
    to the service requirements of the callers each group of servers started:
    Agent 3 (server 3) alone, and Agents 1 and 2 (servers 1 and 2) pooled. For each
    group: mean and standard deviation (ddof=0) of the logarithm of the service
    requirement. Neither varies by period.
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


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    n_arrivals = 0
    observed_minutes = 0.0
    # Service requirements by group: 'agent3' (server 3) and 'agents12' (servers 1 and 2).
    service_by_group = {'agents12': [], 'agent3': []}
    for row in rows:
        # One line per 30-minute period, so each line contributes 30 minutes of observation.
        observed_minutes += PERIOD_MINUTES
        n_arrivals += len(row.get('arrivals', []))
        svc_row = row.get('service') or {}
        for s in SERVERS:
            group = 'agent3' if s == '3' else 'agents12'
            service_by_group[group].extend(float(x) for x in svc_row.get(s, []))

    # Poisson MLE for a constant rate: arrivals per observed minute.
    rate = n_arrivals / observed_minutes

    params = {
        'arrival_rate': float(rate),
        'arrival_rate_unit': 'calls per minute',
        'service_family': 'lognormal',
        'n_arrivals': int(n_arrivals),
        'observed_minutes': float(observed_minutes),
    }
    for group, key in (('agents12', '12'), ('agent3', '3')):
        service = np.asarray(service_by_group[group], dtype=float)
        positive = service[service > 0]
        if positive.size == 0:
            raise ValueError('no positive service requirements in data for group ' + group)

        # Lognormal MLE: mean and standard deviation (ddof=0) of log(service).
        logs = np.log(positive)
        params['service_mu_' + key] = float(logs.mean())
        params['service_sigma_' + key] = float(logs.std(ddof=0))
        params['n_service_' + key] = int(service.size)
        params['n_zero_service_excluded_from_log_fit_' + key] = int(service.size - positive.size)
    return params


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
