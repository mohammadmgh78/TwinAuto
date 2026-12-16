"""Estimate the input models of the help desk from a history file.

Input models (CLAUDE.md, System description, Input models):
  - Arrivals: Poisson with piecewise-constant rate lambda_p per minute,
    one rate per period p = 0..15. MLE: arrivals in period p (balkers
    included) divided by total observed minutes of period p.
  - Service: lognormal, ln X ~ Normal(m, s^2). MLE: m = mean of ln x,
    s = sqrt(mean((ln x - m)^2)) over all service requirements in the data.

Only the `arrivals` and `service` fields of history.jsonl are used here.
"""
import json
import math
import os
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), 'history.jsonl')

    n_records = [0] * N_PERIODS      # observed periods (= days) per period index
    n_arrivals = [0] * N_PERIODS     # arrivals (including balkers) per period index
    services = []                    # all service requirements (minutes)

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f'period out of range in {path}: {p}')
            n_records[p] += 1
            n_arrivals[p] += len(rec.get('arrivals') or [])
            services.extend(float(x) for x in (rec.get('service') or []))

    for p in range(N_PERIODS):
        if n_records[p] == 0:
            raise ValueError(f'no observations for period {p} in {path}')

    lam = [n_arrivals[p] / (PERIOD_MINUTES * n_records[p]) for p in range(N_PERIODS)]

    if not services:
        raise ValueError(f'no service requirements in {path}')
    if any(x <= 0 for x in services):
        raise ValueError('service requirements must be positive for a lognormal fit')
    logs = [math.log(x) for x in services]
    n = len(logs)
    m = sum(logs) / n
    s = math.sqrt(sum((v - m) ** 2 for v in logs) / n)
    if s <= 0:
        raise ValueError('log-standard deviation of service must be positive')

    return {
        'model': {
            'arrivals': 'piecewise-constant Poisson, rate lambda[p] per minute',
            'service': 'lognormal: ln X ~ Normal(m, s^2), same for both servers',
        },
        'period_minutes': PERIOD_MINUTES,
        'lambda': lam,
        'm': m,
        's': s,
        'n_days_per_period': n_records,
        'n_arrivals_per_period': n_arrivals,
        'n_services': n,
        'mean_service': math.exp(m + s * s / 2.0),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f'wrote {out}')
    print('lambda per minute:', [round(x, 5) for x in params['lambda']])
    print('service lognormal m:', round(params['m'], 5), 's:', round(params['s'], 5),
          'mean service:', round(params['mean_service'], 4))
