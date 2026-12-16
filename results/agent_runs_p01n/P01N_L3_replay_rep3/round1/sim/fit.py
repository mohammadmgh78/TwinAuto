"""Estimate the input models of the help desk simulation from history data.

Input models (CLAUDE.md, System description -> Input models):
  * Arrivals: Poisson with piecewise-constant rate lambda_p per period p (0..15).
      lambda_p = (total arrivals in period p, incl. balkers) / (records of p * 30 min)
  * Service: exponential with one shared rate mu.
      mu = (number of service requirements) / (sum of service requirements)
"""
import json
import os
import sys

PERIODS = 16
PERIOD_LENGTH = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, 'history.jsonl')

    n_records = [0] * PERIODS
    n_arrivals = [0] * PERIODS
    n_service = 0
    sum_service = 0.0

    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            if not 0 <= p < PERIODS:
                raise ValueError(f'period {p} out of range 0..{PERIODS - 1}')
            n_records[p] += 1
            # Arrivals include customers who balked.
            n_arrivals[p] += len(rec.get('arrivals') or [])
            for s in rec.get('service') or []:
                n_service += 1
                sum_service += float(s)

    params = {}
    for p in range(PERIODS):
        if n_records[p] == 0:
            raise ValueError(f'no records for period {p}: lambda_{p} cannot be fitted')
        params[f'lambda_{p}'] = n_arrivals[p] / (n_records[p] * PERIOD_LENGTH)

    if n_service == 0 or sum_service <= 0.0:
        raise ValueError('no service requirements in data: mu cannot be fitted')
    params['mu'] = n_service / sum_service
    return params


if __name__ == '__main__':
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(_HERE), 'data')
    params = fit(data_dir)
    out = os.path.join(_HERE, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f'wrote {out}')
    print(json.dumps(params, indent=2))
