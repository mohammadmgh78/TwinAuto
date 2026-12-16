"""Harness fit(): Poisson rate per period; lognormal service per agent, and pooled over agents (the planted error)."""
import json
from pathlib import Path

import numpy as np


def fit(data_dir):
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl', encoding='utf8')]
    days = len({r['day'] for r in recs})
    cnt = np.zeros(16)
    for r in recs:
        cnt[r['period']] += len(r['arrivals'])
    by = {j: np.array([s for r in recs for s in r['service'][j]]) for j in ('1', '2', '3')}
    raw = np.concatenate(list(by.values()))
    out = {'rates': list(cnt / (days * 30.0)), 'mu': float(np.log(raw).mean()), 'sigma': float(np.log(raw).std()),
           'mu_agent': {}, 'sigma_agent': {}}
    for j, x in by.items():
        out['mu_agent'][j] = float(np.log(x).mean())
        out['sigma_agent'][j] = float(np.log(x).std())
    return out
