"""Harness fit(): Poisson rate per period and type; lognormal service; patience per type by censored maximum
likelihood (Weibull, and exponential for the planted error). A customer who started service after waiting w had a
patience longer than w (censored); a customer who hung up after waiting w had patience w.
config 'naive_patience': ignore the censored customers (fit to hang-ups only), a common mistake."""
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / 'config.json').read_text()) if (HERE / 'config.json').exists() else {}


def weibull_mle(x, c):
    """x: patience observed (hang-ups); c: waits of served customers (censored, > 0 only)."""
    def nll(v):
        k, lam = math.exp(v[0]), math.exp(v[1])
        return -(np.sum(np.log(k / lam) + (k - 1) * np.log(x / lam) - (x / lam) ** k) - np.sum((c / lam) ** k))
    r = minimize(nll, [0.0, math.log(max(np.mean(x), 1e-3))], method='Nelder-Mead', options={'xatol': 1e-8, 'fatol': 1e-8})
    return math.exp(r.x[0]), math.exp(r.x[1])


def fit(data_dir):
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl', encoding='utf8')]
    days = len({r['day'] for r in recs})
    cp, cs = np.zeros(16), np.zeros(16)
    for r in recs:
        cp[r['period']] += len(r['arrivals_premium'])
        cs[r['period']] += len(r['arrivals_standard'])
    raw = np.array([s for r in recs for s in r['service']])
    out = {'rates_p': list(cp / (days * 30.0)), 'rates_s': list(cs / (days * 30.0)),
           'mu': float(np.log(raw).mean()), 'sigma': float(np.log(raw).std()),
           'pat_shape': {}, 'pat_scale': {}, 'pat_mean': {}}
    out['svc_mean'] = float(raw.mean())
    for cls in 'PS':
        types = 'PS' if CFG.get('pooled_patience') else cls
        x = np.array([h[2] for r in recs for h in r['hangups'] if h[1] in types])
        c = np.array([s[3] for r in recs for s in r['starts'] if s[1] in types and s[3] > 0])   # [time, type, agent, wait]
        if CFG.get('naive_patience'):
            c = np.array([])
        k, lam = weibull_mle(x, c)
        out['pat_shape'][cls], out['pat_scale'][cls] = k, lam
        out['pat_mean'][cls] = float((x.sum() + c.sum()) / max(len(x), 1))
    return out
