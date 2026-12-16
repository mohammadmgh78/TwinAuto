"""Estimate the help-desk input models from a data folder.

Input models (from the System description, *Input models*):
  * Arrivals: piecewise-constant Poisson rate per period, lam[p] =
    (arrivals in period p over all days) / (number of days * 30).
  * Service requirements: lognormal, log(S) ~ Normal(mu_log, sigma).
    mu_log = mean of log(S); sigma = standard deviation of log(S) with
    divisor n (maximum likelihood).

Only data_dir/history.jsonl is used: it holds the recorded arrival times and
the service requirements, which are the inputs named above.
"""
import json
import math
import os
import sys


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
    n_days = len({int(r['day']) for r in records})
    if n_days == 0:
        raise ValueError('no records found in history.jsonl')

    # Arrivals: one rate per period, same on every day.
    n_arr = [0] * 16
    for r in records:
        n_arr[int(r['period'])] += len(r['arrivals'])
    lam = [n_arr[p] / (n_days * 30.0) for p in range(16)]

    # Service requirements: lognormal MLE over all requirements in all records.
    logs = []
    for r in records:
        for s in r['service']:
            s = float(s)
            if s <= 0.0:
                raise ValueError('non-positive service requirement: %r' % s)
            logs.append(math.log(s))
    n = len(logs)
    if n == 0:
        raise ValueError('no service requirements found')
    mu_log = sum(logs) / n
    sigma = math.sqrt(sum((x - mu_log) ** 2 for x in logs) / n)

    return {'lam': lam, 'mu_log': mu_log, 'sigma': sigma}


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
