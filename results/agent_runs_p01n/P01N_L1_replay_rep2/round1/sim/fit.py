"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (System description, *Input models*):
  1. Arrivals: Poisson process, one rate lambda_p per period p = 0..15 (customers per minute).
     MLE = number of arrivals in period p / total observed minutes of period p.
  2. Service requirements: lognormal, X = exp(mu + sigma Z), one (mu, sigma) for the whole system.
     MLE = mean and standard deviation (ddof=0) of ln(X) over all customers, each counted once.
     Service requirements come from the `service` field of history.jsonl; each customer starts
     service in exactly one period, so each appears once.
  3. Remaining service at t_start uses the fitted (mu, sigma); no parameter is estimated for it.

Only data/history.jsonl is read. events.csv is not used.
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    rows = []
    with open(path, 'r', encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    arrival_count = np.zeros(N_PERIODS)
    observed_periods = np.zeros(N_PERIODS, dtype=int)
    days = set()
    services = []

    for row in rows:
        p = int(row['period'])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f'period {p} outside 0..{N_PERIODS - 1}')
        days.add(row['day'])
        observed_periods[p] += 1
        arrival_count[p] += len(row['arrivals'])
        services.extend(float(x) for x in row['service'])

    missing = [p for p in range(N_PERIODS) if observed_periods[p] == 0]
    if missing:
        raise ValueError(f'no observations for periods {missing}; cannot estimate their arrival rate')

    observed_minutes = observed_periods * PERIOD_MINUTES
    arrival_rate = arrival_count / observed_minutes

    svc = np.asarray(services, dtype=float)
    if svc.size < 2:
        raise ValueError('not enough service requirements to fit the lognormal')
    if np.any(~np.isfinite(svc)) or np.any(svc <= 0):
        raise ValueError('service requirements must be positive and finite')
    log_svc = np.log(svc)
    mu = float(np.mean(log_svc))
    sigma = float(np.std(log_svc, ddof=0))
    if not sigma > 0:
        raise ValueError('fitted sigma is not positive')

    return {
        'arrival_rate': [float(x) for x in arrival_rate],          # customers per minute, per period
        'arrival_count': [int(x) for x in arrival_count],
        'observed_minutes': [float(x) for x in observed_minutes],
        'service_mu': mu,                                          # mean of ln X (minutes)
        'service_sigma': sigma,                                    # sd of ln X
        'n_service': int(svc.size),
        'n_days': len(days),
        'n_periods_rows': len(rows),
    }


def _main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(params, fh, indent=2)
    print(json.dumps(params, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(_main(sys.argv))
