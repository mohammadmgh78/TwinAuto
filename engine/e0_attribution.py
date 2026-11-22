"""Subtrace W table and regression-tree attribution for P01 (extended paper, Sections 3.2-3.3).

For each candidate (the correct simulator and four planted faults), on the certification
days of the main history with input models fitted on the repair days:
  1. Run all 2^S = 4 configurations (including full replay), R replications per period.
  2. W1 per configuration and output, plus B bootstrapped W1 values.
  3. Attribution dataset with factors (Arrivals, Service, Logic) and the W = 0 anchor row.
  4. Regression-tree importance scores and a linear model with two-way interactions.

Usage: python -I engine/e0_attribution.py [--R 100] [--B 100]
"""
import argparse
import json
import pickle
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import attribution, runner, stats  # noqa: E402
from engine.e0 import DATA_PATH, OUT_DIR, REF_PATH, mh  # noqa: E402
from engine.power_check import FAULTS, faulty  # noqa: E402

CONFIGS = [(0, 0), (0, 1), (1, 0), (1, 1)]
NAMES = ['Arrivals', 'Service', 'Logic']
OUT_NAMES = ['Y1', 'Y2']


def run_case(args):
    name, R, B, seed = args
    with open(DATA_PATH, 'rb') as f:
        data = pickle.load(f)
    model = faulty(mh.fit_input_models(data['repair']), FAULTS[name][1])
    cand = runner.load_candidate(REF_PATH)
    for k, v in FAULTS[name][0].items():
        setattr(cand, k, v)
    recs = data['certify']
    y = np.array([r['y'] for r in recs])
    rng = np.random.default_rng(seed)
    table, boot, pits = [], {k: {} for k in range(2)}, {}
    for bits in CONFIGS:
        reps = runner.run_config(cand, recs, bits, R, model, rng)['reps']
        for k in range(2):
            u = stats.randomized_pit(reps[:, :, k], y[:, k], rng)
            pits[f"{''.join(map(str, bits))}_{OUT_NAMES[k]}"] = np.round(u, 5).tolist()
            w = stats.w1_uniform(u)
            wb = attribution.bootstrap_w(reps[:, :, k], y[:, k], B, rng)
            boot[k][bits] = wb
            table.append({'config': ''.join(map(str, bits)), 'output': OUT_NAMES[k], 'W1': round(w, 4),
                          'boot_mean': round(float(wb.mean()), 4), 'boot_sd': round(float(wb.std()), 4)})
    attrib = {}
    for k in range(2):
        X, W = attribution.build_dataset(boot[k], B)
        attrib[OUT_NAMES[k]] = {'tree': attribution.tree_importance(X, W, NAMES, seed=seed),
                                'linear': attribution.linear_effects(X, W, NAMES)}
    return name, {'table': table, 'attribution': attrib, 'pit': pits}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--R', type=int, default=100)
    ap.add_argument('--B', type=int, default=100)
    ap.add_argument('--seed', type=int, default=11)
    a = ap.parse_args()
    with ProcessPoolExecutor(max_workers=len(FAULTS)) as ex:
        results = dict(ex.map(run_case, [(n, a.R, a.B, a.seed) for n in FAULTS]))
    with open(OUT_DIR / 'attribution.json', 'w') as f:
        json.dump(results, f, indent=1)
    null_q95 = float(np.quantile(stats.null_w1(240), 0.95))
    print(f'W1 null: mean {stats.null_w1(240).mean():.4f}, 95th percentile {null_q95:.4f} (T = 240)')
    print('configs: (arrivals, service), 1 = historical, 0 = simulated; 11 = full replay')
    for name, res in results.items():
        print(f'\n=== {name} ===')
        print('  config  ' + '  '.join(f'{o:>22s}' for o in OUT_NAMES))
        for c in ['00', '01', '10', '11']:
            cells = []
            for o in OUT_NAMES:
                r = next(x for x in res['table'] if x['config'] == c and x['output'] == o)
                cells.append(f"W={r['W1']:.3f} (boot {r['boot_mean']:.3f}±{r['boot_sd']:.3f})")
            print(f'  {c:6s}  ' + '  '.join(f'{s:>22s}' for s in cells))
        for o in OUT_NAMES:
            t = res['attribution'][o]['tree']
            imp = '  '.join(f'{k}={v:.3f}' for k, v in t['importance'].items())
            print(f'  tree importance {o}: {imp}   (sim. error RSS/df {t["sim_error_rss_per_df"]:.2e})')


if __name__ == '__main__':
    main()
