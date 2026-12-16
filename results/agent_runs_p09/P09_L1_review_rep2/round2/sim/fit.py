"""Estimate the input models of the help-desk simulator from history.jsonl.

Input models (from the System description, *Input models*):
  * Arrivals: Poisson process, one constant rate per half-hour period p
    (calls per minute). MLE: arrivals recorded in period p over all days
    divided by the observed minutes of period p (30 min per day).
  * Service requirements: two lognormal groups.
      group A: Agents 1 and 2, pooled over all days.
      group B: Agent 3, over all days.
    MLE of mu and sigma of ln X within each group (ddof 0).

Only history.jsonl is read. events.csv is not used.
"""

import json
import math
import os
import sys

PERIOD_MINUTES = 30.0
GROUP_OF_AGENT = {'1': 'A', '2': 'A', '3': 'B'}


def _lognormal_mle(values):
    n = len(values)
    if n < 2:
        raise ValueError('need at least two service requirements per group to fit a lognormal')
    logs = [math.log(v) for v in values]
    mu = sum(logs) / n
    sigma = math.sqrt(sum((v - mu) ** 2 for v in logs) / n)  # MLE (ddof=0)
    return {'family': 'lognormal', 'mu': float(mu), 'sigma': float(sigma), 'n': int(n)}


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    arrival_counts = {}      # period -> arrivals recorded in that period (all days)
    records_per_period = {}  # period -> number of (day, period) records
    group_values = {'A': [], 'B': []}

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            arrival_counts[p] = arrival_counts.get(p, 0) + len(rec.get('arrivals', []))
            records_per_period[p] = records_per_period.get(p, 0) + 1
            service = rec.get('service', {}) or {}
            for agent_key, group in GROUP_OF_AGENT.items():
                for x in service.get(agent_key, []) or []:
                    x = float(x)
                    if x > 0:
                        group_values[group].append(x)

    n_periods = max(records_per_period) + 1 if records_per_period else 0
    rates = []
    for p in range(n_periods):
        exposure = records_per_period.get(p, 0) * PERIOD_MINUTES
        rates.append(arrival_counts.get(p, 0) / exposure if exposure > 0 else 0.0)

    return {
        'period_minutes': PERIOD_MINUTES,
        'n_periods': n_periods,
        'arrival_rates': [float(r) for r in rates],  # calls per minute, period 0..n-1
        'arrival_counts': [int(arrival_counts.get(p, 0)) for p in range(n_periods)],
        'arrival_records': [int(records_per_period.get(p, 0)) for p in range(n_periods)],
        'service': {
            'A': _lognormal_mle(group_values['A']),  # Agents 1 and 2
            'B': _lognormal_mle(group_values['B']),  # Agent 3
        },
        'group_of_agent': dict(GROUP_OF_AGENT),
    }


def _main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out)
    for g in ('A', 'B'):
        s = params['service'][g]
        print(f'group {g}: mu = {s["mu"]:.4f} sigma = {s["sigma"]:.4f} n = {s["n"]}')


if __name__ == '__main__':
    _main(sys.argv)
