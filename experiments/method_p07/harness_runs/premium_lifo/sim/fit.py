"""Harness fit(): a Poisson rate per period and type; service lognormal (and its mean for the exponential error)."""
import json
from pathlib import Path

import numpy as np


def fit(data_dir):
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl', encoding='utf8')]
    days = len({r['day'] for r in recs})
    cp, cs = np.zeros(16), np.zeros(16)
    for r in recs:
        cp[r['period']] += len(r['arrivals_premium'])
        cs[r['period']] += len(r['arrivals_standard'])
    raw = np.array([s for r in recs for s in r['service']])
    return {'rates_p': list(cp / (days * 30.0)), 'rates_s': list(cs / (days * 30.0)),
            'mu': float(np.log(raw).mean()), 'sigma': float(np.log(raw).std()), 'svc_mean': float(raw.mean())}
