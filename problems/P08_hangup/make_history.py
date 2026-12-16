"""History of P08 (two types, customers hang up; the true system is the P08 harness simulator with no config).

30 days of 16 half-hour periods, each day starts empty. Days 1-15 repair, 16-30 certify. Seed 2031 fixed before any
result. Every record keeps, for the test only, the patience that makes the period reproducible: for each arrival (by
type, in order) and each customer waiting at the period start, its wait at hang-up if it hung up in this period,
else None (it did not hang up in this period).
"""
import copy
import importlib.util
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
M = HERE.parent.parent / 'experiments' / 'method_p08'
spec = importlib.util.spec_from_file_location('p08', M / 'harness' / 'simulator.py')
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)
sys.path.insert(0, str(M))
import today as td  # noqa: E402

SCALE = 0.95
RATES_P = SCALE * np.array([0.15, 0.20, 0.30, 0.40, 0.45, 0.40, 0.25, 0.20,
                            0.20, 0.30, 0.40, 0.45, 0.40, 0.30, 0.20, 0.15])
RATES_S = SCALE * np.array([0.25, 0.35, 0.50, 0.60, 0.65, 0.55, 0.40, 0.30,
                            0.35, 0.50, 0.60, 0.65, 0.55, 0.45, 0.35, 0.25])
SIGMA = math.sqrt(math.log(1 + 0.5 ** 2))
MU = math.log(3.0) - SIGMA ** 2 / 2
SHAPE = 2.5
SCALE_P, SCALE_S = 10.0 / math.gamma(1 + 1 / SHAPE), 4.0 / math.gamma(1 + 1 / SHAPE)   # means 10 and 4 minutes
TRUE = {'rates_p': list(RATES_P), 'rates_s': list(RATES_S), 'mu': MU, 'sigma': SIGMA,
        'pat_shape': {'P': SHAPE, 'S': SHAPE}, 'pat_scale': {'P': SCALE_P, 'S': SCALE_S}}


def fixed_patience(state, log):
    """Patience fixed to what happened in the period (see the module docstring)."""
    arr = {-(i + 1): c['arr'] for i, c in enumerate(state['queue'])}
    order = {'P': [], 'S': []}
    hang = {}
    for t, k, c, _, cls in log:
        if k == 'arrive':
            arr[c] = t
            order[cls].append(c)
        elif k == 'hangup':
            hang[c] = t - arr[c]
    queue = [dict(c, patience=hang.get(-(i + 1))) for i, c in enumerate(state['queue'])]
    return queue, {x: [hang.get(c) for c in order[x]] for x in 'PS'}


def main(days=30, seed=2031):
    rng = np.random.default_rng(seed)
    recs = []
    for d in range(days):
        st = {'queue': [], 'servers': [None] * 3, 'today': td.new(d + 1)}
        for p in range(16):
            ap = sim._poisson(RATES_P[p], rng, 0.0, 30.0)
            as_ = sim._poisson(RATES_S[p], rng, 0.0, 30.0)
            svc = [float(x) for x in rng.lognormal(MU, SIGMA, size=200)]
            o = sim.simulate_period(copy.deepcopy(st), p,
                                    {'arrivals_premium': ap, 'arrivals_standard': as_, 'service': svc},
                                    rng, params=TRUE, record=True)
            used = o['service_used']
            assert used < 200
            log = [(t, k, c, None if s is None else s - 1, cls) for t, k, c, s, cls in o['events']]
            queue, pat = fixed_patience(st, o['events'])
            nxt = td.advance(st['today'], st, o['events'])
            rec_state = dict(copy.deepcopy(st), queue=queue)
            recs.append({'day': d, 'period': p, 'state': rec_state, 'arrivals_premium': ap, 'arrivals_standard': as_,
                         'service': svc[:used], 'patience': pat, 'y': o['y'], 'log': log,
                         'starts': nxt['starts'][len(st['today']['starts']):],
                         'hangups': nxt['hangups'][len(st['today']['hangups']):]})
            # times in nxt are relative to the next period; put them back relative to this period
            for key in ('starts', 'hangups'):
                recs[-1][key] = [[round(r[0] + 30.0, 6)] + r[1:] for r in recs[-1][key]]
            e = o['state']
            st = {'queue': [{'arr': c['arr'] - 30.0, 'cls': c['cls']} for c in e['queue']],
                  'servers': [None if s is None else {**s, 'arr': s['arr'] - 30.0} for s in e['servers']],
                  'today': nxt}
    data = {'repair': [r for r in recs if r['day'] < 15], 'certify': [r for r in recs if r['day'] >= 15],
            'true_model': TRUE, 'seed': seed}
    (HERE / 'data').mkdir(exist_ok=True)
    with open(HERE / 'data' / 'history.pkl', 'wb') as f:
        pickle.dump(data, f)
    for k in ('repair', 'certify'):
        y = np.array([r['y'] for r in data[k]])
        n = {x: sum(len(r['arrivals_premium' if x == 'P' else 'arrivals_standard']) for r in data[k]) for x in 'PS'}
        h = {x: sum(1 for r in data[k] for q in r['hangups'] if q[1] == x) for x in 'PS'}
        low = sum(1 for r in data[k] for e in r['log'] if e[1] == 'start' and e[4] == 'S')
        print(k, len(data[k]), 'periods; arrivals', n, 'hang-ups', h, 'mean y', np.round(np.nanmean(y, axis=0), 3),
              'nan', np.isnan(y).sum(axis=0))


if __name__ == '__main__':
    main()
