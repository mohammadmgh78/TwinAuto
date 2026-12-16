"""Estimate the input models of the call-centre simulator.

Input models (from CLAUDE.md, System description):
  * Premium / Standard arrivals: Poisson process, piecewise-constant rate per
    half-hour period of the day. MLE rate = arrivals in that period over all
    days / (number of days * 30 minutes).
  * Service requirements: lognormal(mu, sigma) for all customers.
    MLE: mu = mean of ln(requirements), sigma = standard deviation of
    ln(requirements), dividing by the number of values.

Run as a script to write sim/params.json for a data folder:
    python sim/fit.py data
"""
import json
import math
import os
import sys


PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    hist_path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    days = set()
    n_prem = [0] * N_PERIODS
    n_std = [0] * N_PERIODS
    log_serv = []

    with open(hist_path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            days.add(rec['day'])
            per = int(rec['period'])
            n_prem[per] += len(rec.get('arrivals_premium') or [])
            n_std[per] += len(rec.get('arrivals_standard') or [])
            for x in rec.get('service') or []:
                x = float(x)
                if not x > 0.0:
                    raise ValueError('non-positive service requirement %r in %s' % (x, hist_path))
                log_serv.append(math.log(x))

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days found in %s' % hist_path)
    if not log_serv:
        raise ValueError('no service requirements found in %s' % hist_path)

    exposure = n_days * PERIOD_MINUTES
    premium_rates = [n / exposure for n in n_prem]
    standard_rates = [n / exposure for n in n_std]

    n = len(log_serv)
    mu = sum(log_serv) / n
    sigma = math.sqrt(sum((v - mu) ** 2 for v in log_serv) / n)  # MLE: divide by n

    return {
        'premium_rates': premium_rates,
        'standard_rates': standard_rates,
        'mu': mu,
        'sigma': sigma,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out_path)
    print(json.dumps(params, indent=2))
