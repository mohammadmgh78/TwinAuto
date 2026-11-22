"""P02 harness check before agents (E0-style).

1. Full replay of the reference simulator reproduces the history exactly.
2. Attribution on planted errors, with input models fitted on the repair days, mirroring the
   extended paper's Cases 1-4: correct, logic error only (strict priority, no aging),
   input-model error only (exponential service, same mean), both errors.

Usage: python -I engine/p02_check.py [--R 100] [--B 100]
"""
import argparse
import itertools
import json
import math
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import attribution, runner, stats  # noqa: E402

P02 = ROOT / 'problems' / 'P02_callcenter'
REF = P02 / 'reference' / 'sim.py'
DATA = P02 / 'data' / 'history.pkl'
OUT = ROOT / 'results' / 'P02_check'
INPUTS = ('arrivals_premium', 'arrivals_standard', 'service')
FACTORS = ['Arrivals P', 'Arrivals S', 'Service', 'Logic']
CONFIGS = list(itertools.product([0, 1], repeat=3))
CASES = {'1 correct': (False, False), '2 service error': (False, True),
         '3 logic error': (True, False), '4 both errors': (True, True)}


def run_case(args):
    name, R, B, seed = args
    logic_err, svc_err = CASES[name]
    with open(DATA, 'rb') as f:
        data = pickle.load(f)
    sys.path.insert(0, str(P02 / 'reference'))
    import make_history as mh
    model = mh.fit_input_models(data['repair'])
    if svc_err:
        model = dict(model, family='exp')
    cand = runner.load_candidate(REF)
    if logic_err:
        cand.AGING_MIN = math.inf
    recs = data['certify']
    y = np.array([r['y'] for r in recs])
    rng = np.random.default_rng(seed)
    table, boot = [], {k: {} for k in range(2)}
    for bits in CONFIGS:
        reps = runner.run_config(cand, recs, bits, R, model, rng, INPUTS)['reps']
        for k in range(2):
            u = stats.randomized_pit(reps[:, :, k], y[:, k], rng)
            w = stats.w1_uniform(u)
            boot[k][bits] = attribution.bootstrap_w(reps[:, :, k], y[:, k], B, rng)
            table.append({'config': ''.join(map(str, bits)), 'output': f'y{k + 1}', 'W1': round(w, 4),
                          'p': float(stats.pvalue(w, len(recs)))})
    imp = {}
    for k in range(2):
        X, W = attribution.build_dataset(boot[k], B)
        imp[f'y{k + 1}'] = attribution.tree_importance(X, W, FACTORS)['importance']
    return name, {'table': table, 'importance': imp}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--R', type=int, default=100)
    ap.add_argument('--B', type=int, default=100)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    OUT.mkdir(parents=True, exist_ok=True)
    with open(DATA, 'rb') as f:
        data = pickle.load(f)
    cand = runner.load_candidate(REF)
    y_rep, logs = runner.replay(cand, data['certify'], data['true_model'], np.random.default_rng(0), INPUTS)
    y = np.array([r['y'] for r in data['certify']])
    exact = np.isclose(y, y_rep, equal_nan=True).all(axis=1).mean()
    print(f'replay exact share: {exact:.3f}')
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = dict(ex.map(run_case, [(n, a.R, a.B, 11) for n in CASES]))
    res['replay_exact_share'] = float(exact)
    (OUT / 'attribution.json').write_text(json.dumps(res, indent=1))
    for name in CASES:
        print(f'\n=== case {name}')
        for k in ('y1', 'y2'):
            ws = '  '.join(f"{r['config']}:{r['W1']:.3f}" for r in res[name]['table'] if r['output'] == k)
            imp = '  '.join(f'{f}={v:.2f}' for f, v in res[name]['importance'][k].items())
            print(f'  {k} W1  {ws}\n     importance  {imp}')


if __name__ == '__main__':
    main()
