"""P1 (balking version) fit(): every variant of the input models from the records, so that config.json can choose.

  rates_p, rates_s   Poisson rate per class and period;  rate_flat  one rate per class for the whole day
  svc_cls / svc_pooled / svc_server / svc_period   lognormal (mean and sd of log service) per class / for all /
                                                   per agent / per period
Records: the training history (list of period records with 'arrivals' and 'starts')."""
import numpy as np


def _ln(x):
    x = np.log(np.asarray(x, float))
    return [float(x.mean()), float(x.std())]


def fit_records(recs):
    days = len({r['day'] for r in recs})
    cnt = {'P': np.zeros(16), 'S': np.zeros(16)}
    for r in recs:
        for a in r['arrivals']:
            cnt[a['cls']][r['period']] += 1
    st = [dict(s, period=r['period']) for r in recs for s in r['starts']]
    return {'rates_p': list(cnt['P'] / (days * 30.0)), 'rates_s': list(cnt['S'] / (days * 30.0)),
            'rate_flat': {c: float(cnt[c].sum() / (days * 16 * 30.0)) for c in 'PS'},
            'svc_cls': {c: _ln([s['service'] for s in st if s['cls'] == c]) for c in 'PS'},
            'svc_pooled': _ln([s['service'] for s in st]),
            'svc_server': {str(j): _ln([s['service'] for s in st if s['server'] == j]) for j in (1, 2, 3)},
            'svc_period': [_ln([s['service'] for s in st if s['period'] == p]) for p in range(16)]}
