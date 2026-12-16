"""P11 harness fit(): visits (pairs: a second arrival within 1 minute of an unpaired first) and per-patient rates;
urgent share; lognormal triage and consultation by urgency."""
import json
from pathlib import Path

import numpy as np


def _ln(x):
    x = np.log(np.asarray(x, float))
    return [float(x.mean()), float(x.std())] if len(x) > 1 else [1.0, 0.5]


def fit(data_dir):
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl', encoding='utf8')]
    days = len({r['day'] for r in recs})
    cnt, vis = np.zeros(16), np.zeros(16)
    pairs = visits = urg = n = 0
    for r in recs:
        ts = sorted(a['t'] for a in r['arrivals'])
        cnt[r['period']] += len(ts)
        i = 0
        while i < len(ts):
            visits += 1
            vis[r['period']] += 1
            if i + 1 < len(ts) and ts[i + 1] - ts[i] < 1.0:
                pairs += 1
                i += 2
            else:
                i += 1
        for a in r['arrivals']:
            urg += a['cls'] == 'U'
            n += 1
    st = [s for r in recs for s in r['starts']]
    return {'rates': list(cnt / (days * 30.0)), 'visit_rates': list(vis / (days * 30.0)),
            'p_pair': pairs / max(visits, 1), 'pair_gap': 1.0, 'p_urgent': urg / max(n, 1),
            'nurse': _ln([s['service'] for s in st if s['server'] == 1]),
            'doctor': {c: _ln([s['service'] for s in st if s['server'] > 1 and s['cls'] == c]) for c in 'UR'},
            'doctor_pooled': _ln([s['service'] for s in st if s['server'] > 1])}
