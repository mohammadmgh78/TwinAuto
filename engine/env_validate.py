"""Validate an agent-built simulator from outside its folder (subtrace-conditional validation).

Runs the agent's sim/simulator.py on days 1-15 (what the agent has) or days 16-30 (held out),
for the 2^S - 1 configurations other than full replay, and reports W1, Holm-adjusted p-values and regression-tree
importance. Results go to results/agent_runs/<folder name>/.

If the agent's folder has sim/fit.py with fit(data_dir) and simulate_period accepts params=,
the input-model estimation error is accounted for: the agent's own fit is rerun on day-bootstrap
resamples of the repair data, replications cycle through the refits, and p-values use the
calibrated null (engine/uncertainty.py). Otherwise the exact i.i.d.-uniform null is used.

Usage (from the TwinAuto folder):
  python -I engine/env_validate.py --problem P02 --folder C:/TwinAutoRuns/P02_clear_feedback_run1 --round 1
  python -I engine/env_validate.py --problem P02 --folder ... --split certify --tag final
"""
import argparse
import importlib.util
import inspect
import json
import os
import pickle
import sys
import tempfile
import time
import traceback
import types
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import attribution, runner, stats, uncertainty  # noqa: E402
from engine.problems import PROBLEMS, config_name, configs  # noqa: E402

OUT_ROOT = ROOT / 'results' / 'agent_runs'
OUT_NAMES = ('y1', 'y2')
ALPHA = 0.05
N_REFITS = 20


def stochastic_configs(problem):
    """All configurations except full replay (all inputs historical). Full replay is not run or
    tested; it enters only the importance table, as the reference row (real logic) with W = 0."""
    return [b for b in configs(problem) if not all(b)]


def _import(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_agent_sim(folder):
    """Import the agent's simulator (and fit.py, if any) and wrap them for the engine."""
    folder = Path(folder).resolve()
    cwd = os.getcwd()
    os.chdir(folder)  # agent code may load its own files relative to its folder
    sys.path.insert(0, str(folder / 'sim'))
    try:
        mod = _import(folder / 'sim' / 'simulator.py', f'agent_sim_{abs(hash(str(folder)))}')
        fitmod = _import(folder / 'sim' / 'fit.py', f'agent_fit_{abs(hash(str(folder)))}') \
            if (folder / 'sim' / 'fit.py').exists() else None
    finally:
        os.chdir(cwd)
    takes_params = 'params' in inspect.signature(mod.simulate_period).parameters

    def simulate_period(state, period, fixed, model, rng):
        if model is not None and takes_params:
            out = mod.simulate_period(state, period, fixed, rng, params=model)
        else:
            out = mod.simulate_period(state, period, fixed, rng)
        y = out['y']
        return {'y': tuple(float('nan') if v is None else float(v) for v in y), 'n_fallback': 0}

    return types.SimpleNamespace(simulate_period=simulate_period, raw=mod, fit=fitmod,
                                 takes_params=takes_params, folder=folder)


def refit_ensemble(cand, problem, records, n, seed):
    """Rerun the agent's own fit() on day-bootstrap resamples of the repair data."""
    from experiments.agent_env.export import export_data
    rng = np.random.default_rng(seed)
    days = sorted({r['day'] for r in records})
    by_day = {d: [r for r in records if r['day'] == d] for d in days}
    models = []
    cwd = os.getcwd()
    try:
        os.chdir(cand.folder)
        for b in range(n):
            pick = rng.choice(days, size=len(days), replace=True)
            resampled = []
            for new_day, d in enumerate(pick):
                resampled += [dict(r, day=new_day) for r in by_day[d]]
            with tempfile.TemporaryDirectory() as tmp:
                export_data(problem, resampled, Path(tmp))
                if (cand.folder / 'data' / 'daily_cutoff.csv').exists():
                    # the agent was given the daily cutoffs; resample them with their days
                    with open(Path(tmp) / 'daily_cutoff.csv', 'w', encoding='utf8') as f:
                        f.write('day,cutoff_minutes\n')
                        for new_day, d in enumerate(pick):
                            f.write(f"{new_day + 1},{round(by_day[d][0]['theta_day'], 3)}\n")
                models.append(cand.fit.fit(tmp))
    finally:
        os.chdir(cwd)
    return models


def validate(folder, problem, split='repair', R=100, B=100, seed=2026):
    P = PROBLEMS[problem]
    with open(P['data'], 'rb') as f:
        data = pickle.load(f)
    records = data[split]
    cand = load_agent_sim(folder)
    rng = np.random.default_rng(seed)
    model, calibrated, note = None, False, 'exact i.i.d. null (no usable fit.py)'
    if cand.fit is not None and cand.takes_params:
        try:
            model = refit_ensemble(cand, problem, data['repair'], N_REFITS, seed)
            calibrated, note = True, f'calibrated null with {N_REFITS} refits of the agent fit.py'
        except Exception:
            note = 'exact i.i.d. null (fit.py failed: ' + traceback.format_exc(limit=1).strip()[-200:] + ')'
    y = np.array([r['y'] for r in records])
    rows, boot = [], {k: {} for k in range(2)}
    for bits in stochastic_configs(problem):
        res = runner.run_config(cand, records, bits, R, model, rng, P['inputs'])
        for k in range(2):
            u = stats.randomized_pit(res['reps'][:, :, k], y[:, k], rng)
            w = stats.w1_uniform(u)
            if calibrated:
                null = uncertainty.calibrated_null(res['reps'][:, :, k], res['member'], 1000, rng)
                p = (1 + np.sum(null >= w)) / 1001
            else:
                p = stats.pvalue(w, len(records))
            boot[k][bits] = attribution.bootstrap_w(res['reps'][:, :, k], y[:, k], B, rng)
            rows.append({'config': config_name(problem, bits), 'bits': list(bits), 'output': OUT_NAMES[k],
                         'W1': round(w, 4), 'p': float(p), 'mean_pit': round(float(u.mean()), 3)})
    for k in range(2):  # Holm across the stochastic configurations (full replay is not run)
        idx = [i for i, r in enumerate(rows) if r['output'] == OUT_NAMES[k]]
        for i, ph in zip(idx, stats.holm([rows[i]['p'] for i in idx])):
            rows[i]['p_holm'] = round(float(ph), 4)
    importance = {}
    for k in range(2):
        X, W = attribution.build_dataset(boot[k], B)
        importance[OUT_NAMES[k]] = attribution.tree_importance(X, W, P['factors'])['importance']
    return {'problem': problem, 'split': split, 'T': len(records), 'R': R, 'null': note,
            'rows': rows, 'importance': importance, 'factors': P['factors']}


def validate_joint(folder, problem, split='repair', R=100, B=50, seed=2026, n_null=1000):
    """Joint bivariate test (engine/joint.py, the user's NRL notebook): one W2 per configuration,
    Holm over the 2^S - 1 configurations other than full replay. Full replay is run only to
    enter the importance table (candidate logic row, untested), next to the anchor row (real logic, W = 0)."""
    from engine import joint
    P = PROBLEMS[problem]
    with open(P['data'], 'rb') as f:
        data = pickle.load(f)
    records = data[split]
    cand = load_agent_sim(folder)
    rng = np.random.default_rng(seed)
    model, calibrated, note = None, False, 'leave-one-out null from the simulator\'s own replications'
    if cand.fit is not None and cand.takes_params:
        try:
            model = refit_ensemble(cand, problem, data['repair'], N_REFITS, seed)
            calibrated, note = True, f'null from {N_REFITS} refits of the agent fit.py (other-member KDE)'
        except Exception:
            note = 'leave-one-out null (fit.py failed: ' + traceback.format_exc(limit=1).strip()[-200:] + ')'
    y = np.array([r['y'] for r in records])
    rows, boot = [], {}
    for bits in stochastic_configs(problem):
        res = runner.run_config(cand, records, bits, R, model, rng, P['inputs'])
        w = joint.w2_joint(joint.pit_pairs(res['reps'], y))
        member = res['member'] if calibrated else None
        null = joint.null_w2(joint.null_pool(res['reps'], member), n_null, rng, member)
        p = (1 + np.sum(null >= w)) / (1 + n_null)
        w1 = [stats.w1_uniform(stats.randomized_pit(res['reps'][:, :, k], y[:, k], rng)) for k in range(2)]
        boot[bits] = joint.bootstrap_w2(res['reps'], y, B, rng)
        rows.append({'config': config_name(problem, bits), 'bits': list(bits), 'W2': round(w, 4),
                     'null_q95': round(float(np.quantile(null, 0.95)), 4), 'p': float(p),
                     'W1_y1': round(w1[0], 4), 'W1_y2': round(w1[1], 4)})
    for r, ph in zip(rows, stats.holm([r['p'] for r in rows])):
        r['p_holm'] = round(float(ph), 4)
    # Importance table only (as in the NRL notebook): the simulator's own full-replay row
    # (all inputs historical, candidate logic). It is not tested and not reported. The anchor row
    # (all historical, real logic, W = 0) is added by build_dataset.
    full = tuple([1] * len(P['inputs']))
    res = runner.run_config(cand, records, full, R, model, rng, P['inputs'])
    boot[full] = joint.bootstrap_w2(res['reps'], y, B, rng)
    X, W = attribution.build_dataset(boot, B)
    imp = attribution.tree_importance(X, W, P['factors'])['importance']
    return {'problem': problem, 'split': split, 'T': len(records), 'R': R, 'null': note, 'test': 'joint',
            'rows': rows, 'importance': imp, 'factors': P['factors']}


def validate_joint_multi(folder, problem, split='repair', n_seeds=3, R=100, B=50, base_seed=2026):
    runs = [validate_joint(folder, problem, split, R=R, B=B, seed=base_seed + 101 * s) for s in range(n_seeds)]
    out = dict(runs[0])
    rows = []
    for i, r in enumerate(runs[0]['rows']):
        ws = [run['rows'][i]['W2'] for run in runs]
        rows.append(dict(r, W2=round(float(np.mean(ws)), 4), W2_min=min(ws), W2_max=max(ws), W2_seeds=ws,
                         null_q95=round(float(np.mean([run['rows'][i]['null_q95'] for run in runs])), 4),
                         p_holm=round(float(np.mean([run['rows'][i]['p_holm'] for run in runs])), 4),
                         W1_y1=round(float(np.mean([run['rows'][i]['W1_y1'] for run in runs])), 4),
                         W1_y2=round(float(np.mean([run['rows'][i]['W1_y2'] for run in runs])), 4)))
    out['rows'] = rows
    out['importance'] = {f: round(float(np.mean([run['importance'][f] for run in runs])), 4) for f in out['factors']}
    out['importance_seeds'] = [run['importance'] for run in runs]
    out['n_seeds'] = n_seeds
    return out


def to_markdown_joint(res, round_no=None):
    multi = res.get('n_seeds', 1) > 1
    head = '## Validation results' + (f' (round {round_no})' if round_no else '') + '\n\n'
    head += (f"Historical periods used: {res['T']}. Runs per period and configuration: {res['R']}. "
             'One **joint test of both outputs (y1, y2)** per configuration: the pair of recorded outputs is '
             'transformed to a pair of PIT values (Rosenblatt transform, y1 then y2 given y1), and W₂ is the '
             'distance between the 240 PIT pairs and the uniform distribution on the unit square. '
             'W₂ is never 0, even for a correct model; compare it with the "95% if correct" column '
             f"(the 95th percentile of W₂ when your model is right). p-values: {res['null']}; Holm-adjusted "
             'over the 7 configurations (full replay is not tested).')
    if multi:
        head += (f" Each value is the mean over {res['n_seeds']} independent runs; the range across runs is in "
                 'brackets. p-values are averaged and approximate.')
    head += '\n\n| Configuration | W₂ | 95% if correct | p-value (Holm) |\n|---|---|---|---|\n'
    for r in res['rows']:
        w = f"{r['W2']:.3f} [{r['W2_min']:.3f}–{r['W2_max']:.3f}]" if multi else f"{r['W2']:.3f}"
        head += f"| {r['config']} | {w} | {r['null_q95']:.3f} | {r['p_holm']:.3f} |\n"
    f = res['factors']
    head += ('\n**Importance scores (shares, sum to 1):**\n\n| ' + ' | '.join(f) + ' |\n|' + '---|' * len(f) + '\n| '
             + ' | '.join(f"{res['importance'][x]:.2f}" for x in f) + ' |\n')
    return head


def validate_multi(folder, problem, split='repair', n_seeds=3, R=100, B=100, base_seed=2026):
    """Run validate() with several seeds and average: W1 mean with min/max, Holm p mean,
    importance mean. Reduces the run-to-run noise found in P03."""
    runs = [validate(folder, problem, split, R=R, B=B, seed=base_seed + 101 * s) for s in range(n_seeds)]
    out = dict(runs[0])
    rows = []
    for i, r in enumerate(runs[0]['rows']):
        ws = [run['rows'][i]['W1'] for run in runs]
        ps = [run['rows'][i]['p_holm'] for run in runs]
        rows.append(dict(r, W1=round(float(np.mean(ws)), 4), W1_min=round(min(ws), 4), W1_max=round(max(ws), 4),
                         W1_seeds=ws, p_holm=round(float(np.mean(ps)), 4)))
    out['rows'] = rows
    out['importance'] = {o: {f: round(float(np.mean([run['importance'][o][f] for run in runs])), 4)
                             for f in runs[0]['factors']} for o in runs[0]['importance']}
    out['importance_seeds'] = [run['importance'] for run in runs]
    out['n_seeds'] = n_seeds
    return out


def to_markdown(res, round_no=None):
    head = '## Validation results' + (f' (round {round_no})' if round_no else '') + '\n\n'
    head += (f"Historical periods used: {res['T']}. Runs per period and configuration: {res['R']}. "
             'Typical W₁ for a correct model: about 0.02; above about 0.04 is unusual. '
             f"p-values: {res['null']}.")
    multi = res.get('n_seeds', 1) > 1
    if multi:
        head += (f" Each value is the mean over {res['n_seeds']} independent runs (different random seeds); "
                 'the range across runs is shown in brackets. p-values are averaged and approximate.')
    head += '\n\n'
    t = '| Configuration | Output | W₁ | p-value (Holm) |\n|---|---|---|---|\n'
    for r in res['rows']:
        w = f"{r['W1']:.3f} [{r['W1_min']:.3f}–{r['W1_max']:.3f}]" if multi else f"{r['W1']:.3f}"
        t += f"| {r['config']} | {r['output']} | {w} | {r['p_holm']:.3f} |\n"
    f = res['factors']
    imp = ('\n**Importance scores (shares, sum to 1):**\n\n| Output | ' + ' | '.join(f) + ' |\n|'
           + '---|' * (len(f) + 1) + '\n')
    for o, d in res['importance'].items():
        imp += f'| {o} | ' + ' | '.join(f'{d[x]:.2f}' for x in f) + ' |\n'
    return head + t + imp


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--problem', default='P01', choices=list(PROBLEMS))
    ap.add_argument('--folder', required=True)
    ap.add_argument('--split', default='repair', choices=['repair', 'certify'])
    ap.add_argument('--round', type=int, default=None)
    ap.add_argument('--tag', default=None)
    ap.add_argument('--R', type=int, default=100)
    ap.add_argument('--seeds', type=int, default=1)
    ap.add_argument('--joint', action='store_true', help='joint bivariate test (engine/joint.py)')
    a = ap.parse_args()
    out = OUT_ROOT / Path(a.folder).name
    out.mkdir(parents=True, exist_ok=True)
    tag = a.tag or (f'round{a.round}' if a.round else 'check')
    t0 = time.time()
    try:
        if a.joint:
            res = (validate_joint_multi(a.folder, a.problem, a.split, n_seeds=a.seeds, R=a.R) if a.seeds > 1
                   else validate_joint(a.folder, a.problem, a.split, R=a.R))
            md = to_markdown_joint(res, a.round)
        else:
            res = (validate_multi(a.folder, a.problem, a.split, n_seeds=a.seeds, R=a.R) if a.seeds > 1
                   else validate(a.folder, a.problem, a.split, R=a.R))
            md = to_markdown(res, a.round)
    except Exception:
        res = {'error': traceback.format_exc()}
        md = '## Validation results\n\nThe validation could not run your simulator:\n\n```\n' + \
             traceback.format_exc(limit=4) + '```\n'
    res['seconds'] = round(time.time() - t0, 1)
    (out / f'{tag}.json').write_text(json.dumps(res, indent=1), encoding='utf8')
    (out / f'{tag}.md').write_text(md, encoding='utf8')
    print(md)


if __name__ == '__main__':
    main()
