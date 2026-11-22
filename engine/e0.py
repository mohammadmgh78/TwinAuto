"""E0: harness check. The reference simulator is the candidate, so every test should pass.

Parts
  A  Full-trace replay reproduces the history exactly (outputs and event logs).
  B  One history: subtrace tests (Y1, Y2 separately, Holm across configurations) on the
     certification data, with (i) the true input models and (ii) models fitted on repair data.
     Also the full-trace exceedance test.
  C  Type I error: M independent histories, each with its own fit, R small (the rank PIT is
     exact for any R under a correct model, so small R is enough to check calibration).
  D  W1 noise floor under the null versus the rough 0.31/sqrt(T) estimate in the draft.

Usage (from the TwinAuto folder):
  python -I engine/e0.py --parts ABCD --M 200 --workers 10
"""
import argparse
import json
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import logic, runner, stats, uncertainty  # noqa: E402

P01 = ROOT / 'problems' / 'P01_helpdesk'
sys.path.insert(0, str(P01 / 'reference'))
import make_history as mh  # noqa: E402

N_BOOT = 20  # input-model ensemble size; replications cycle through members
VARIANTS = ('true_model', 'fitted_model', 'fitted_bootstrap', 'fitted_bootstrap_calibrated')
REF_PATH = P01 / 'reference' / 'sim.py'
DATA_PATH = P01 / 'data' / 'history.pkl'
OUT_DIR = ROOT / 'results' / 'E0'
CONFIGS = [(0, 0), (0, 1), (1, 0)]   # the Holm family; (1, 1) is the full-trace logic test
EPS, GAMMA = (0.5, 0.05), (0.05, 0.05)
ALPHA = 0.05
OUTPUTS = ('Y1 mean time in system', 'Y2 Server 2 busy fraction')


def subtrace_tests(cand, records, model, R, rng, calibrate=False, n_null=1000):
    """calibrate=True (needs an ensemble model): p-values from the calibrated null that accounts
    for shared parameter error. Otherwise the exact i.i.d.-uniform null."""
    y = np.array([r['y'] for r in records])
    rows = []
    for bits in CONFIGS:
        res = runner.run_config(cand, records, bits, R, model, rng)
        for k in range(2):
            u = stats.randomized_pit(res['reps'][:, :, k], y[:, k], rng)
            w = stats.w1_uniform(u)
            if calibrate:
                null = uncertainty.calibrated_null(res['reps'][:, :, k], res['member'], n_null, rng)
                p = (1 + np.sum(null >= w)) / (1 + n_null)
            else:
                p = stats.pvalue(w, len(records))
            rows.append({'config': list(bits), 'output': k, 'W1': w,
                         'p': float(p), 'fallback': res['fallback']})
    for k in range(2):
        ks = [i for i, r in enumerate(rows) if r['output'] == k]
        for i, ph in zip(ks, stats.holm([rows[i]['p'] for i in ks])):
            rows[i]['p_holm'] = float(ph)
            rows[i]['reject'] = bool(ph < ALPHA)
    return rows


def part_a(data):
    cand = runner.load_candidate(REF_PATH)
    recs = data['certify']
    y_rep, logs = runner.replay(cand, recs, data['true_model'], np.random.default_rng(0))
    y = np.array([r['y'] for r in recs])
    ex = logic.exceedance_test(y, y_rep, EPS, GAMMA)
    return {'max_abs_diff': [float(v) for v in np.nanmax(np.abs(y - y_rep), axis=0)],
            'logs_identical_share': logic.logs_match(logs, [r['log'] for r in recs]),
            'exceedance_rho': ex['rho'].tolist(), 'exceedance_accept': ex['accept'].tolist()}


def models_for(repair, true_model, seed):
    """The three input-model variants compared in E0."""
    ens = uncertainty.day_bootstrap_models(repair, mh.fit_input_models, N_BOOT, np.random.default_rng(seed))
    return {'true_model': true_model,
            'fitted_model': mh.fit_input_models(repair),
            'fitted_bootstrap': ens,
            'fitted_bootstrap_calibrated': ens}


def _run_variants(cand, certify, models, R, seed, variants=None):
    return {name: subtrace_tests(cand, certify, models[name], R, np.random.default_rng(seed),
                                 calibrate=name.endswith('calibrated'))
            for name in (variants or VARIANTS)}


def part_b(data, R, seed):
    cand = runner.load_candidate(REF_PATH)
    models = models_for(data['repair'], data['true_model'], seed)
    return _run_variants(cand, data['certify'], models, R, seed)


def _one_history(args):
    m, R, variants = args
    cand = runner.load_candidate(REF_PATH)
    recs = mh.generate(30, seed=100_000 + m)
    repair, certify = recs[:15 * 16], recs[15 * 16:]
    models = models_for(repair, cand.TRUE_MODEL, 300_000 + m)
    return _run_variants(cand, certify, models, R, 200_000 + m, variants)


def part_c(M, R, workers, variants=None):
    variants = variants or VARIANTS
    with ProcessPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(_one_history, [(m, R, variants) for m in range(M)]))
    summary = {}
    for name in variants:
        per = {}
        for k in range(2):
            raw = np.array([[r['p'] < ALPHA for r in res[name] if r['output'] == k] for res in results])
            fam = np.array([any(r['reject'] for r in res[name] if r['output'] == k) for res in results])
            per[OUTPUTS[k]] = {'raw_reject_rate_by_config': dict(zip(map(str, CONFIGS), raw.mean(0).tolist())),
                               'holm_family_reject_rate': float(fam.mean())}
        summary[name] = per
    return {'M': M, 'R': R, 'T': 240, 'alpha': ALPHA, 'summary': summary,
            'mc_se_at_alpha': float(np.sqrt(ALPHA * (1 - ALPHA) / M))}


def part_d():
    return {str(T): {'mean_W1_null': float(stats.null_w1(T).mean()), 'rough_0.31/sqrtT': 0.313 / np.sqrt(T),
                     'q95_W1_null': float(np.quantile(stats.null_w1(T), 0.95))}
            for T in (24, 80, 240, 480)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--parts', default='ABCD')
    ap.add_argument('--R', type=int, default=99)
    ap.add_argument('--M', type=int, default=200)
    ap.add_argument('--R-typeI', type=int, default=19)
    ap.add_argument('--workers', type=int, default=10)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--variants', default='', help='comma-separated subset of VARIANTS for part C')
    a = ap.parse_args()

    with open(DATA_PATH, 'rb') as f:
        data = pickle.load(f)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    results = {}
    for part, fn in (('A', lambda: part_a(data)), ('B', lambda: part_b(data, a.R, a.seed)),
                     ('C', lambda: part_c(a.M, a.R_typeI, a.workers, [v for v in a.variants.split(',') if v])), ('D', part_d)):
        if part in a.parts:
            t0 = time.time()
            results[part] = fn()
            results[part + '_seconds'] = round(time.time() - t0, 1)
            print(f'part {part} done in {results[part + "_seconds"]}s', flush=True)
            with open(OUT_DIR / f'e0_part{part}.json', 'w') as f:
                json.dump(results[part], f, indent=1)
    print(json.dumps({k: v for k, v in results.items() if k != 'B'}, indent=1)[:6000])
    if 'B' in results:
        for name, rows in results['B'].items():
            print(f'\n[B] {name}')
            for r in rows:
                print(f"  {runner.label(r['config']):32s} {OUTPUTS[r['output']]:28s} "
                      f"W1={r['W1']:.4f} p={r['p']:.4f} p_holm={r['p_holm']:.4f} reject={r['reject']}")


if __name__ == '__main__':
    main()
