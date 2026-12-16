"""History of P09 (help desk; a back-office agent helps on the phones; the true system is the P09 harness simulator
with no config).

30 days of 16 half-hour periods, each day starts empty. Days 1-15 repair, 16-30 certify. Seed 2041 fixed before any
result. Each record: the state at the period start (with the day's record so far), the arrival times, the service
requirements of the calls each agent started in the period (in order), the event log and the outputs.
"""
import copy
import importlib.util
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
M = HERE.parent.parent / 'experiments' / 'method_p09'
spec = importlib.util.spec_from_file_location('p09', M / 'harness' / 'simulator.py')
sim = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sim)
sys.path.insert(0, str(M))
import today as td  # noqa: E402

RATES = [0.30, 0.40, 0.55, 0.70, 0.75, 0.65, 0.50, 0.40, 0.40, 0.55, 0.70, 0.75, 0.70, 0.55, 0.40, 0.30]
CV = 0.5
SIGMA = math.sqrt(math.log(1 + CV ** 2))
MEANS = {'1': 3.0, '2': 3.0, '3': 6.0}
MU = {j: math.log(m) - SIGMA ** 2 / 2 for j, m in MEANS.items()}
TRUE = {'rates': RATES, 'mu_agent': MU, 'sigma_agent': {j: SIGMA for j in MEANS}}


def main(days=30, seed=2041):
    rng = np.random.default_rng(seed)
    recs = []
    for d in range(days):
        st = {'queue': [], 'servers': [None] * 3, 'today': td.new(d + 1)}
        for p in range(16):
            arr = sim._poisson(RATES[p], rng, 0.0, 30.0)
            pool = {j: [float(x) for x in rng.lognormal(MU[j], SIGMA, size=100)] for j in MEANS}
            o = sim.simulate_period(copy.deepcopy(st), p, {'arrivals': arr, 'service': pool}, rng, params=TRUE,
                                    record=True)
            used = o['service_used']
            assert max(used.values()) < 100
            nxt = td.advance(st['today'], st, o['events'])
            recs.append({'day': d, 'period': p, 'state': copy.deepcopy(st), 'arrivals': arr,
                         'service': {j: pool[j][:used[j]] for j in MEANS}, 'y': o['y'], 'log': o['events'],
                         'starts': [[round(r[0] + 30.0, 6)] + r[1:] for r in nxt['starts'][len(st['today']['starts']):]]})
            e = o['state']
            st = {'queue': [{'arr': c['arr'] - 30.0} for c in e['queue']],
                  'servers': [None if s is None else {**s, 'arr': s['arr'] - 30.0} for s in e['servers']],
                  'today': nxt}
    data = {'repair': [r for r in recs if r['day'] < 15], 'certify': [r for r in recs if r['day'] >= 15],
            'true_model': TRUE, 'seed': seed}
    (HERE / 'data').mkdir(exist_ok=True)
    with open(HERE / 'data' / 'history.pkl', 'wb') as f:
        pickle.dump(data, f)
    for k in ('repair', 'certify'):
        y = np.array([r['y'] for r in data[k]])
        n = sum(len(r['arrivals']) for r in data[k])
        st3 = sum(1 for r in data[k] for e in r['log'] if e[1] == 'start' and e[3] == 3)
        print(k, len(data[k]), 'periods; arrivals', n, 'starts by agent 3', st3, 'mean y', np.round(np.nanmean(y, axis=0), 3),
              'nan', np.isnan(y).sum(axis=0))
    return data


if __name__ == '__main__':
    main()
