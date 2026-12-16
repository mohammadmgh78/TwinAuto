"""P12 harness fit(): Poisson rate per period, mean order size, pick time lognormal with mean a + b x size (truth) and
pooled (the documents), lognormal pack time."""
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
    sizes = []
    for r in recs:
        cnt[r['period']] += len(r['arrivals'])
        sizes += [a['size'] for a in r['arrivals']]
    st = [s for r in recs for s in r['starts']]
    pk = [s for s in st if s['server'] < 3]
    x = np.array([s['size'] for s in pk], float)
    y = np.array([s['service'] for s in pk], float)
    b, a = np.polyfit(x, y, 1)
    resid = np.log(y / (a + b * x))
    return {'rates': list(cnt / (days * 30.0)), 'size_mean': float(np.mean(sizes)),
            'pick_a': float(a), 'pick_b': float(b), 'pick_sigma': float(np.sqrt(np.var(resid))),
            'pick_pooled': _ln(y), 'pack': _ln([s['service'] for s in st if s['server'] == 3]),
            'pack_exp': float(np.mean([s['service'] for s in st if s['server'] == 3])),
            'rate_flat': float(cnt.sum() / (days * 16 * 30.0))}
