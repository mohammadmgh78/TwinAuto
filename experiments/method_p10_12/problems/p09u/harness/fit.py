"""P2 harness fit(): Poisson rate per period; lognormal service per agent (truth) and pooled (the planted error)."""
import json
from pathlib import Path

import numpy as np


def _ln(x):
    x = np.log(np.asarray(x, float))
    return [float(x.mean()), float(x.std())] if len(x) > 1 else [1.0, 0.5]


def fit(data_dir):
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl', encoding='utf8')]
    days = len({r['day'] for r in recs})
    cnt = np.zeros(16)
    for r in recs:
        cnt[r['period']] += len(r['arrivals'])
    st = [s for r in recs for s in r['starts']]
    return {'rates': list(cnt / (days * 30.0)),
            'svc': {str(j): _ln([s['service'] for s in st if s['server'] == j]) for j in (1, 2, 3)},
            'svc_pooled': _ln([s['service'] for s in st]),
            'rate_flat': float(cnt.sum() / (days * 16 * 30.0))}
