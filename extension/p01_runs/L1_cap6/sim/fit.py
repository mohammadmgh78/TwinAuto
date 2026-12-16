"""Harness fit() for the planted-fault suite: correct estimators, optionally biased by config.json."""
import json
from pathlib import Path

import numpy as np

CFG_PATH = Path(__file__).resolve().parent / 'config.json'


def fit(data_dir):
    cfg = json.loads(CFG_PATH.read_text()) if CFG_PATH.exists() else {}
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl', encoding='utf8')]
    days = len({r['day'] for r in recs})
    counts = np.zeros(16)
    for r in recs:
        counts[r['period']] += len(r['arrivals'])
    raw = np.array([s for r in recs for s in r['service']])
    svc = np.log(raw)
    extra = {'svc_mean': float(raw.mean() * cfg.get('service_scale', 1.0))} if cfg.get('exp_service') else {}
    if cfg.get('uni_service'):
        extra.update(svc_min=float(raw.min()), svc_max=float(raw.max()))
    return {**extra, 'rates': list(counts / (days * 30.0) * cfg.get('rate_scale', 1.0)),
            'mu': float(svc.mean() + np.log(cfg.get('service_scale', 1.0))), 'sigma': float(svc.std())}
