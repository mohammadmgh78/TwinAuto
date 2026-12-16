"""History of P07 (two types, cutoff with memory of the last starts; the true system is the harness simulator with no config).

30 days of 16 half-hour periods, each day starts empty. Days 1-15 repair, 16-30 certify. Seed 2030 was fixed
before looking at any result. Every state carries the record of the day so far ('today', see
method_p07/today.py). The base cutoff is 5 minutes on every day (nothing is hidden).
"""
import copy
import importlib.util
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parent.parent / 'experiments' / 'method_p07' / 'harness' / 'simulator.py'
spec = importlib.util.spec_from_file_location('p07', SIM)
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)
sys.path.insert(0, str(SIM.parent.parent))
import today as td  # noqa: E402
RATES_P = 0.85 * np.array([0.15, 0.20, 0.30, 0.40, 0.45, 0.40, 0.25, 0.20,
                           0.20, 0.30, 0.40, 0.45, 0.40, 0.30, 0.20, 0.15])
RATES_S = 0.85 * np.array([0.25, 0.35, 0.50, 0.60, 0.65, 0.55, 0.40, 0.30,
                           0.35, 0.50, 0.60, 0.65, 0.55, 0.45, 0.35, 0.25])
SIGMA = math.sqrt(math.log(1 + 0.5 ** 2))
MU = math.log(3.0) - SIGMA ** 2 / 2
TRUE = {'rates_p': list(RATES_P), 'rates_s': list(RATES_S), 'mu': MU, 'sigma': SIGMA}


def main(days=30, seed=2030):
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
            recs.append({'day': d, 'period': p, 'state': copy.deepcopy(st), 'arrivals_premium': ap,
                         'arrivals_standard': as_, 'service': svc[:used], 'y': o['y'],
                         'log': [(t, k, c, None if s is None else s - 1, cls) for t, k, c, s, cls in o['events']]})
            e = o['state']
            st = {'queue': [{'arr': c['arr'] - 30.0, 'cls': c['cls']} for c in e['queue']],
                  'servers': [None if s is None else {**s, 'arr': s['arr'] - 30.0} for s in e['servers']],
                  'today': td.advance(st['today'], st, o['events'])}
    data = {'repair': [r for r in recs if r['day'] < 15], 'certify': [r for r in recs if r['day'] >= 15],
            'true_model': TRUE, 'seed': seed}
    (HERE / 'data').mkdir(exist_ok=True)
    with open(HERE / 'data' / 'history.pkl', 'wb') as f:
        pickle.dump(data, f)
    for k in ('repair', 'certify'):
        y = np.array([r['y'] for r in data[k]])
        print(k, len(data[k]), 'periods, starts', sum(len(r['service']) for r in data[k]),
              'mean wait P %.2f S %.2f' % (np.nanmean(y[:, 0]), np.nanmean(y[:, 1])), 'nan', int(np.isnan(y).sum()))


if __name__ == '__main__':
    main()
