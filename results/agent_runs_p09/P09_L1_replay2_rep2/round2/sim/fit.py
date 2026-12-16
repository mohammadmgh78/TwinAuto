"""Estimate the input models of the help-desk simulator from a data folder.

Input models (System description, Input models 1 and 2):
  1. Arrivals: Poisson process with one constant rate per half-hour period (0-15).
     Rate of period p = (number of arrivals in period p over all days) / (days * 30).
  2. Service times: lognormal, one distribution per agent (1, 2, 3).
     For each agent k, mu_k and sigma_k are the maximum-likelihood estimates from
     ln S over the service requirements of the calls that agent k started
     (recorded in history.jsonl).
"""
import json
import os
import sys

import numpy as np

_SIM_DIR = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_DATA = os.path.join(os.path.dirname(_SIM_DIR), 'data')
PERIOD_MINUTES = 30.0
N_PERIODS = 16


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Returns a JSON-serializable dict of parameters:
      arrival_rate: list of 16 rates (callers per minute), index = period
      service_mu, service_sigma: lists of 3 (agents 1, 2, 3); for agent k,
        ln S ~ Normal(service_mu[k-1], service_sigma[k-1])
    """
    rows = _read_history(data_dir)
    n_days = len({r['day'] for r in rows})

    counts = np.zeros(N_PERIODS, dtype=float)
    service = {1: [], 2: [], 3: []}
    for r in rows:
        counts[int(r['period'])] += len(r['arrivals'])
        for k in (1, 2, 3):
            service[k].extend(r['service'].get(str(k), []))

    arrival_rate = counts / (n_days * PERIOD_MINUTES)
    mus, sigmas = [], []
    for k in (1, 2, 3):
        log_s = np.log(np.asarray(service[k], dtype=float))
        mus.append(float(log_s.mean()))
        sigmas.append(float(log_s.std(ddof=0)))

    return {
        'arrival_rate': [float(x) for x in arrival_rate],
        'service_mu': mus,
        'service_sigma': sigmas,
    }


if __name__ == '__main__':
    data_dir = sys.argv[1] if len(sys.argv) > 1 else _DEFAULT_DATA
    params = fit(data_dir)
    out_path = os.path.join(_SIM_DIR, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
