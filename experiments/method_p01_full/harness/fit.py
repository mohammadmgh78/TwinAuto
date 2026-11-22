"""Harness fit(): per-period Poisson rates and one lognormal for service (as in the System description)."""
import json
from pathlib import Path

import numpy as np


def fit(data_dir):
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl', encoding='utf8')]
    days = len({r['day'] for r in recs})
    counts = np.zeros(16)
    for r in recs:
        counts[r['period']] += len(r['arrivals'])
    svc = np.log([s for r in recs for s in r['service']])
    return {'rates': list(counts / (days * 30.0)), 'mu': float(svc.mean()), 'sigma': float(svc.std())}
