"""Estimate input models for the call-center simulator."""
import csv
import json
import os

import numpy as np

PERIOD_LEN = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir. Returns a JSON-serializable dict."""
    hist = []
    with open(os.path.join(data_dir, 'history.jsonl')) as f:
        for line in f:
            line = line.strip()
            if line:
                hist.append(json.loads(line))

    # Arrivals: nonhomogeneous Poisson, piecewise constant per half-hour period and class (MLE).
    rates = {'P': [], 'S': []}
    for cls, key in (('P', 'arrivals_premium'), ('S', 'arrivals_standard')):
        for p in range(N_PERIODS):
            counts = [len(h.get(key) or []) for h in hist if int(h['period']) == p]
            rates[cls].append(float(np.mean(counts)) / PERIOD_LEN if counts else None)
        known = [r for r in rates[cls] if r is not None]
        fill = float(np.mean(known)) if known else 0.0
        rates[cls] = [fill if r is None else r for r in rates[cls]]

    # Service: lognormal, common to both classes (MLE on the log scale, unbiased sd).
    serv = np.array([x for h in hist for x in (h.get('service') or []) if x is not None and x > 0],
                    dtype=float)
    if len(serv):
        logs = np.log(serv)
        mu = float(logs.mean())
        sigma = float(logs.std(ddof=1)) if len(logs) > 1 else 0.0
    else:
        mu, sigma = float(np.log(3.0)), 0.0

    # Daily cutoff theta: unknown for future days, so it is modelled as random:
    # uniform on [min - r/(n-1), max + r/(n-1)] (unbiased endpoint estimates).
    cut = []
    cpath = os.path.join(data_dir, 'daily_cutoff.csv')
    if os.path.exists(cpath):
        with open(cpath) as f:
            for row in csv.DictReader(f):
                cut.append(float(row['cutoff_minutes']))
    if len(cut) >= 2:
        lo, hi = min(cut), max(cut)
        ext = (hi - lo) / (len(cut) - 1)
        theta = {'dist': 'uniform', 'low': max(0.0, lo - ext), 'high': hi + ext,
                 'observed': cut, 'mean': float(np.mean(cut))}
    elif len(cut) == 1:
        theta = {'dist': 'uniform', 'low': cut[0], 'high': cut[0], 'observed': cut, 'mean': cut[0]}
    else:
        theta = {'dist': 'uniform', 'low': 5.0, 'high': 5.0, 'observed': [], 'mean': 5.0}

    return {
        'period_length': PERIOD_LEN,
        'n_servers': 3,
        'arrival_rate_premium': rates['P'],   # per minute, by period
        'arrival_rate_standard': rates['S'],  # per minute, by period
        'service': {'dist': 'lognormal', 'mu': mu, 'sigma': sigma,
                    'mean': float(np.exp(mu + sigma ** 2 / 2)), 'n': int(len(serv))},
        'cutoff': theta,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, '..', 'data'))
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
