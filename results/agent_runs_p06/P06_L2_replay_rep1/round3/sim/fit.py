"""Estimate the input models of the call-centre simulator.

Input models (CLAUDE.md, System description, Input models):
  1. Premium arrivals: Poisson process, 16 rates (calls/min), one per period.
     MLE: arrivals in period p summed over all days / (n_days * 30).
  2. Standard arrivals: same form, its own 16 rates.
  3. Service requirements: lognormal. ln(requirement) ~ Normal(mu, sigma).
     MLE: mu = mean of ln(x); sigma = sqrt(mean((ln x - mu)^2)) (divisor n).

Usage:  python fit.py [data_dir]
        (default data_dir is ../data relative to this file; writes sim/params.json)
"""
import json
import math
import os
import sys

PERIOD_LENGTH = 30.0
N_PERIODS = 16


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    records = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    records = _read_history(data_dir)

    n_days = len({r['day'] for r in records})
    if n_days == 0:
        raise ValueError('no days found in history.jsonl')

    premium_counts = [0] * N_PERIODS
    standard_counts = [0] * N_PERIODS
    service_values = []
    for r in records:
        p = int(r['period'])
        premium_counts[p] += len(r.get('arrivals_premium') or [])
        standard_counts[p] += len(r.get('arrivals_standard') or [])
        service_values.extend(float(s) for s in (r.get('service') or []))

    exposure = n_days * PERIOD_LENGTH  # minutes of observation per period
    premium_rates = [c / exposure for c in premium_counts]
    standard_rates = [c / exposure for c in standard_counts]

    n_service = len(service_values)
    if n_service == 0 or any(v <= 0 for v in service_values):
        raise ValueError('no service requirements, or non-positive ones, found')
    logs = [math.log(v) for v in service_values]
    mu = sum(logs) / n_service
    sigma = math.sqrt(sum((x - mu) ** 2 for x in logs) / n_service)  # divisor n

    return {
        'premium_rates': premium_rates,        # calls per minute, index = period
        'standard_rates': standard_rates,      # calls per minute, index = period
        'service_mu': mu,                      # mean of ln(requirement)
        'service_sigma': sigma,                # sd of ln(requirement), divisor n
        'period_length': PERIOD_LENGTH,
        'n_days': n_days,
        'premium_counts': premium_counts,
        'standard_counts': standard_counts,
        'n_service': n_service,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', os.path.join(here, 'params.json'))
