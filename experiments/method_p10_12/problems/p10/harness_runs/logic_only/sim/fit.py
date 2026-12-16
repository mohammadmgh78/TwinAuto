"""P10 harness fit(): Poisson rate per period, type shares, lognormal service per technician and type (truth) and per
type only (the documents)."""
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
    types = {'A': 0, 'B': 0, 'C': 0}
    for r in recs:
        cnt[r['period']] += len(r['arrivals'])
        for a in r['arrivals']:
            types[a['type']] += 1
    n = sum(types.values())
    st = [s for r in recs for s in r['starts']]
    out = {'rates': list(cnt / (days * 30.0)), 'p_type': {k: v / n for k, v in types.items()},
           'svc_type': {t: _ln([s['service'] for s in st if s['type'] == t]) for t in 'ABC'},
           'svc': {str(j): {t: _ln([s['service'] for s in st if s['type'] == t and s['server'] == j]) for t in 'ABC'}
                   for j in (1, 2, 3)}}
    return out
