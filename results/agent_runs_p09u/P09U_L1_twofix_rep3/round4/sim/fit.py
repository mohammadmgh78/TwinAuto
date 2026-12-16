"""Estimate the input models of the help desk simulation from a data folder.

Input models (System description, *Input models*):
  - Arrivals: Poisson process with a separate constant rate lambda_p (calls per
    minute) for each half-hour period p = 0..15, the same on every day, each fitted
    by maximum likelihood: lambda_p = (arrivals in period p, summed over all days)
    / (number of days * 30 minutes).
  - Service requirements: lognormal, with one standard deviation sigma of the
    logarithm (shared by all agents), one mean mu12 of the logarithm for servers 1
    and 2 together, and one mean mu3 of the logarithm for server 3. Fitted by
    maximum likelihood: each group mean is the mean of the logs in that group, and
    sigma is the root of the pooled mean squared deviation of the logs from their
    own group mean (ddof=0).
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
    service = {s: [] for s in SERVERS}
    for row in rows:
        # One line per 30-minute period, so each line contributes 30 minutes of observation.
        observed_minutes += PERIOD_MINUTES
        days.add(row.get('day'))
        n_arrivals += len(row.get('arrivals', []))
        arrivals_by_period[int(row['period'])] += len(row.get('arrivals', []))
        svc_row = row.get('service') or {}
        for s in SERVERS:
            service[s].extend(float(x) for x in svc_row.get(s, []))

    # Group 12: servers 1 and 2 together; group 3: server 3.
    svc12 = np.asarray(service['1'] + service['2'], dtype=float)
    svc3 = np.asarray(service['3'], dtype=float)
    pos12 = svc12[svc12 > 0]
    pos3 = svc3[svc3 > 0]
    if pos12.size == 0 or pos3.size == 0:
        raise ValueError('no positive service requirements on servers 1-2 or on server 3')

    # Lognormal MLE with group-specific means and one common sigma.
    logs12 = np.log(pos12)
    logs3 = np.log(pos3)
    mu12 = float(logs12.mean())
    mu3 = float(logs3.mean())
    n_pos = logs12.size + logs3.size
    ss = float(((logs12 - mu12) ** 2).sum() + ((logs3 - mu3) ** 2).sum())
    sigma = float(np.sqrt(ss / n_pos))

    # Poisson MLE for a constant rate per period: arrivals in the period over all days,
    # divided by (number of days * 30 minutes).
    n_days = len(days)
    rates = [float(a) / (n_days * PERIOD_MINUTES) for a in arrivals_by_period]

    n_service = int(svc12.size + svc3.size)
    n_zero = int((svc12.size - pos12.size) + (svc3.size - pos3.size))
    return {
        'arrival_rates': rates,
        'arrival_rates_unit': 'calls per minute, index = period (0-15)',
        'service_family': 'lognormal',
        'service_mu12': mu12,
        'service_mu3': mu3,
        'service_sigma': sigma,
        'n_arrivals': int(n_arrivals),
        'observed_minutes': float(observed_minutes),
        'n_service': n_service,
        'n_service_servers_1_2': int(svc12.size),
        'n_service_server_3': int(svc3.size),
        'n_zero_service_excluded_from_log_fit': n_zero,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
