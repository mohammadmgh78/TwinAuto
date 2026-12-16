"""Estimate the input models of the help desk simulator.

Input models (System description, *Input models*):
1. Arrivals: one constant rate lambda_p per half-hour period p (0..15),
   lambda_p = (arrivals in period p across all days, balkers included) / (30 * number of days).
2. Service requirements: lognormal, requirement = exp(M + S*Z), Z standard normal.
   M and S fitted by maximum likelihood: the mean and (population) standard deviation
   of the logarithms of all service requirements.

Only the input fields of data/history.jsonl ('day', 'period', 'arrivals', 'service') are used.
"""
import json
import math
import os
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))


def _read_history(path):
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
    rows = _read_history(os.path.join(str(data_dir), 'history.jsonl'))

    days = sorted({int(r['day']) for r in rows})
    n_days = len(days)

    arrival_counts = [0] * N_PERIODS
    service_values = []
    for r in rows:
        p = int(r['period'])
        arrival_counts[p] += len(r.get('arrivals') or [])
        service_values.extend(float(x) for x in (r.get('service') or []))

    if n_days == 0:
        raise ValueError('no days found in history.jsonl')
    if not service_values:
        raise ValueError('no service requirements found in history.jsonl')

    lam = [float(arrival_counts[p]) / (PERIOD_MINUTES * n_days) for p in range(N_PERIODS)]

    if any(x <= 0 for x in service_values):
        raise ValueError('service requirements must be positive for a lognormal fit')

    # Lognormal MLE: M = mean(log x), S = sqrt(mean((log x - M)^2))
    logs = [math.log(x) for x in service_values]
    n = len(logs)
    M = sum(logs) / n
    S = math.sqrt(sum((v - M) ** 2 for v in logs) / n)

    return {
        'lambda': lam,            # arrivals per minute, index = period 0..15
        'M': float(M),            # mean of log service requirement
        'S': float(S),            # std dev of log service requirement
        'n_days': int(n_days),
        'n_arrivals': int(sum(arrival_counts)),
        'n_service': int(len(service_values)),
    }


if __name__ == '__main__':
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, '..', 'data')
    params = fit(data_dir)
    out_path = os.path.join(_HERE, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out_path)
    print(json.dumps(params, indent=2))
