"""Estimate the help-desk input models from a data folder (same format as data/).

Input models (from the System description, 'Input models'):
  * Arrivals: homogeneous Poisson process per period p (0-15), rate lambda_p.
    MLE: number of arrivals in period p (balked ones included) divided by the
    total observed time in period p (30 minutes per record of that period).
  * Service requirements: lognormal with location 0, log(S) ~ Normal(mu, sigma^2).
    MLE over all recorded `service` values, pooled over periods and days:
    mu = mean(log S), sigma = sqrt(mean((log S - mu)^2)).
"""
import json
import math
import os
import sys

PERIOD_LENGTH = 30.0
N_PERIODS = 16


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

    n_arrivals = [0] * N_PERIODS
    n_records = [0] * N_PERIODS
    services = []
    days = set()
    for r in rows:
        p = int(r['period'])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f'period out of range: {p}')
        days.add(r['day'])
        n_records[p] += 1
        n_arrivals[p] += len(r['arrivals'])
        services.extend(float(s) for s in r['service'])

    # MLE of the Poisson rate per period: arrivals / observed minutes.
    arrival_rate = []
    for p in range(N_PERIODS):
        if n_records[p] == 0:
            arrival_rate.append(None)  # no observed time: rate not estimable
        else:
            arrival_rate.append(n_arrivals[p] / (PERIOD_LENGTH * n_records[p]))

    # MLE of the lognormal (location 0) parameters.
    if services:
        if any(s <= 0 for s in services):
            raise ValueError('non-positive service requirement in data')
        logs = [math.log(s) for s in services]
        mu = sum(logs) / len(logs)
        sigma = math.sqrt(sum((x - mu) ** 2 for x in logs) / len(logs))
    else:
        mu = None
        sigma = None

    return {
        'period_length': PERIOD_LENGTH,
        'arrival_rate': arrival_rate,          # index = period 0..15, customers per minute
        'service_mu': mu,
        'service_sigma': sigma,
        # diagnostics (not used by the simulator)
        'n_days': len(days),
        'n_records_per_period': n_records,
        'n_arrivals_per_period': n_arrivals,
        'n_service_samples': len(services),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
