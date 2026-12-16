"""Estimate the help-desk input models from the historical data.

Input models (as named in the System description):
  * Arrivals: Poisson process, one rate per period p (0..15), in calls per minute.
    Estimate: total arrivals in period p over all days / (number of days * 30).
  * Service requirements: lognormal. Agents 1 and 2 share one distribution, Agent 3
    has his own. Each is the same in every period and day.
    Estimate: maximum-likelihood fit (mean and population std of log requirements),
    one fit on Agents 1 and 2 pooled, one fit on Agent 3.

Running this file as a script fits data/ and writes sim/params.json.
"""
import json
import math
import os
import statistics

PERIODS = 16
PERIOD_LENGTH = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Return a JSON-serializable dict of parameters.
    """
    path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    arrival_counts = [0] * PERIODS
    period_lines = [0] * PERIODS
    service_12 = []  # Agents 1 and 2 pooled
    service_3 = []   # Agent 3

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            arrival_counts[p] += len(rec['arrivals'])
            period_lines[p] += 1
            for agent, values in rec['service'].items():
                target = service_3 if str(agent) == '3' else service_12
                target.extend(float(x) for x in values)

    # Poisson rate per period, calls per minute.
    arrival_rate = []
    for p in range(PERIODS):
        if period_lines[p] == 0:
            raise ValueError(f'no history lines for period {p}')
        arrival_rate.append(arrival_counts[p] / (period_lines[p] * PERIOD_LENGTH))

    return {
        'period_length': PERIOD_LENGTH,
        'arrival_rate': [float(r) for r in arrival_rate],  # per minute, index = period
        'service': {
            'agents_1_2': _lognormal_mle(service_12),
            'agent_3': _lognormal_mle(service_3),
        },
    }


def _lognormal_mle(values):
    """Lognormal MLE: mean and population std of the log of positive values."""
    logs = [math.log(x) for x in values if x > 0]
    if not logs:
        raise ValueError('no positive service requirements for this distribution')
    return {
        'family': 'lognormal',
        'mu': float(statistics.fmean(logs)),
        'sigma': float(statistics.pstdev(logs)),
        'n': len(logs),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(here, '..', 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
