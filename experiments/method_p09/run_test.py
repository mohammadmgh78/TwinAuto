"""Validation of the builder's P09 simulator: step replay of the logic, then subtrace-conditional tests.

Run from this folder:
  python -I run_test.py --round 1                 # test on days 1-15 (what the builder has)
  python -I run_test.py --round 1 --deliver       # same, and copy the report to the collector's from_test/
  python -I run_test.py --tag final --split certify --seeds 5   # held-out days 16-30 (never delivered)
  python -I run_test.py --round 1 --joint         # subtrace part: one joint (y1, y2) test per configuration
  python -I run_test.py --round 1 --only replay   # only the step replay (or --only subtrace)

Each run:
  1. copies the builder's sim/ and data/ into submissions/<tag>/ (the exact code that was tested);
  2. Part 1: step replay of every real event (engine/token_replay.py), writes replay_steps.csv;
  3. Part 2: runs the configurations with at least one simulated input (full replay enters only the
     importance table, as the reference row with W = 0);
  4. writes reports/<tag>/report.md and report.json, and appends a line to reports/summary.csv.

If sim/fit.py exists and simulate_period accepts params=, the builder's own fit() is rerun on
day-bootstrap resamples of days 1-15; replications cycle through these refits and p-values use
the calibrated null (engine/uncertainty.py). Otherwise the exact i.i.d.-uniform null is used.
"""
import argparse
import csv
import importlib.util
import inspect
import json
import os
import pickle
import shutil
import sys
import tempfile
import time
import traceback
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engine import attribution, runner, stats, token_replay, uncertainty  # noqa: E402
from engine.export import export_data  # noqa: E402

CONFIG = json.loads((HERE / 'config.json').read_text(encoding='utf8'))
INPUTS = ('arrivals', 'service')
LABELS = ('arrivals', 'service')
FACTORS = ['Arrivals', 'Service', 'Logic']
OUT_NAMES = ('y1', 'y2', 'y3', 'y4')
N_REFITS = 20


def configs():
    return [(0, 0), (0, 1), (1, 0)]  # full replay (1, 1) is not tested


def config_name(bits):
    if all(bits):
        return 'full replay'
    if not any(bits):
        return 'all simulated'
    return ', '.join(f"{l} {'hist' if b else 'sim'}" for l, b in zip(LABELS, bits))


# ---------------------------------------------------------------- loading the candidate

def _import(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_candidate(folder):
    folder = Path(folder).resolve()
    cwd = os.getcwd()
    os.chdir(folder)  # candidate code may load its own files relative to its folder
    sys.path.insert(0, str(folder / 'sim'))
    try:
        mod = _import(folder / 'sim' / 'simulator.py', f'cand_sim_{abs(hash(str(folder)))}')
        fitmod = _import(folder / 'sim' / 'fit.py', f'cand_fit_{abs(hash(str(folder)))}') \
            if (folder / 'sim' / 'fit.py').exists() else None
    finally:
        os.chdir(cwd)
    takes_params = 'params' in inspect.signature(mod.simulate_period).parameters

    def simulate_period(state, period, fixed, model, rng):
        out = (mod.simulate_period(state, period, fixed, rng, params=model)
               if model is not None and takes_params else mod.simulate_period(state, period, fixed, rng))
        return {'y': tuple(float('nan') if v is None else float(v) for v in out['y']), 'n_fallback': 0}

    return types.SimpleNamespace(simulate_period=simulate_period, fit=fitmod, raw=mod.simulate_period,
                                 takes_params=takes_params, folder=folder)


# ---------------------------------------------------------------- part 1: step replay

def run_replay(folder, data, split, rep_dir):
    cand = load_candidate(folder)
    cwd = os.getcwd()
    try:
        os.chdir(cand.folder)
        summ, steps = token_replay.replay(cand.raw, data[split])
    finally:
        os.chdir(cwd)
    with open(rep_dir / 'replay_steps.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['day', 'period', 'time', 'n_waiting', 'longest_wait', 'free_agents',
                    'real_starts', 'model_starts', 'blame', 'detail'])
        for st in steps:
            w.writerow([st['day'], st['period'], st['time'], st['n'], st['w'], token_replay.free_label(st['free']),
                        st['real_start'], st.get('model_start'), '|'.join(st['blame']), st['detail']])
    return summ


def refit_ensemble(cand, records, n, seed):
    """Rerun the candidate's own fit() on day-bootstrap resamples of days 1-15."""
    rng = np.random.default_rng(seed)
    days = sorted({r['day'] for r in records})
    by_day = {d: [r for r in records if r['day'] == d] for d in days}
    models, cwd = [], os.getcwd()
    try:
        os.chdir(cand.folder)
        for _ in range(n):
            pick = rng.choice(days, size=len(days), replace=True)
            resampled = [dict(r, day=new) for new, d in enumerate(pick) for r in by_day[d]]
            with tempfile.TemporaryDirectory() as tmp:
                export_data(resampled, Path(tmp), events=CONFIG.get('events', True))
                models.append(cand.fit.fit(tmp))
    finally:
        os.chdir(cwd)
    return models


def _null_setup(cand, data, seed, calibrated_note, default_note):
    if cand.fit is not None and cand.takes_params:
        try:
            return refit_ensemble(cand, data['repair'], N_REFITS, seed), True, calibrated_note
        except Exception:
            return None, False, default_note + ' (fit.py failed: ' + \
                traceback.format_exc(limit=1).strip()[-200:] + ')'
    return None, False, default_note + ' (no usable fit.py)'


# ---------------------------------------------------------------- the tests

def validate(folder, data, split, R, B, seed):
    """One W1 test per configuration and output; Holm per output; importance per output."""
    records = data[split]
    cand = load_candidate(folder)
    rng = np.random.default_rng(seed)
    model, calibrated, note = _null_setup(cand, data, seed, f'calibrated null from {N_REFITS} refits of fit.py',
                                          'exact i.i.d.-uniform null')
    y = np.array([r['y'] for r in records])
    rows, boot = [], {k: {} for k in range(len(OUT_NAMES))}
    for bits in configs():
        res = runner.run_config(cand, records, bits, R, model, rng, INPUTS)
        for k in range(len(OUT_NAMES)):
            u = stats.randomized_pit(res['reps'][:, :, k], y[:, k], rng)
            w = stats.w1_uniform(u)
            if calibrated:
                null = uncertainty.calibrated_null(res['reps'][:, :, k], res['member'], 1000, rng)
                p, q95 = (1 + np.sum(null >= w)) / 1001, float(np.quantile(null, 0.95))
            else:
                p = stats.pvalue(w, len(records))
                q95 = float(np.quantile(stats.null_w1(len(records)), 0.95))
            boot[k][bits] = attribution.bootstrap_w(res['reps'][:, :, k], y[:, k], B, rng)
            rows.append({'config': config_name(bits), 'bits': list(bits), 'output': OUT_NAMES[k],
                         'W': round(w, 4), 'null_q95': round(q95, 4), 'p': float(p),
                         'mean_pit': round(float(u.mean()), 3)})
    for k in range(len(OUT_NAMES)):
        idx = [i for i, r in enumerate(rows) if r['output'] == OUT_NAMES[k]]
        for i, ph in zip(idx, stats.holm([rows[i]['p'] for i in idx])):
            rows[i]['p_holm'] = round(float(ph), 4)
    importance = {}
    for k in range(len(OUT_NAMES)):
        X, W = attribution.build_dataset(boot[k], B)
        importance[OUT_NAMES[k]] = attribution.tree_importance(X, W, FACTORS)['importance']
    return {'test': 'univariate W1', 'split': split, 'T': len(records), 'R': R, 'null': note,
            'rows': rows, 'importance': importance}


def validate_joint(folder, data, split, R, B, seed, n_null=1000):
    """One joint (y1, y2) W2 test per configuration (Rosenblatt PIT); Holm over configurations."""
    from engine import joint
    records = data[split]
    cand = load_candidate(folder)
    rng = np.random.default_rng(seed)
    model, calibrated, note = _null_setup(cand, data, seed, f'null from {N_REFITS} refits of fit.py',
                                          "leave-one-out null from the simulator's own replications")
    y = np.array([r['y'] for r in records])
    rows, boot = [], {}
    for bits in configs():
        res = runner.run_config(cand, records, bits, R, model, rng, INPUTS)
        w = joint.w2_joint(joint.pit_pairs(res['reps'], y))
        member = res['member'] if calibrated else None
        null = joint.null_w2(joint.null_pool(res['reps'], member), n_null, rng, member)
        p = (1 + np.sum(null >= w)) / (1 + n_null)
        boot[bits] = joint.bootstrap_w2(res['reps'], y, B, rng)
        rows.append({'config': config_name(bits), 'bits': list(bits), 'output': 'joint', 'W': round(w, 4),
                     'null_q95': round(float(np.quantile(null, 0.95)), 4), 'p': float(p)})
    for r, ph in zip(rows, stats.holm([r['p'] for r in rows])):
        r['p_holm'] = round(float(ph), 4)
    full = (1, 1)  # importance table only: the candidate's own full-replay row
    res = runner.run_config(cand, records, full, R, model, rng, INPUTS)
    boot[full] = joint.bootstrap_w2(res['reps'], y, B, rng)
    X, W = attribution.build_dataset(boot, B)
    imp = attribution.tree_importance(X, W, FACTORS)['importance']
    return {'test': 'joint W2', 'split': split, 'T': len(records), 'R': R, 'null': note,
            'rows': rows, 'importance': {'joint': imp}}


def run_seeds(fn, folder, data, split, R, B, n_seeds, base_seed=2026):
    runs = [fn(folder, data, split, R, B, base_seed + 101 * s) for s in range(n_seeds)]
    if n_seeds == 1:
        return runs[0]
    out = dict(runs[0])
    rows = []
    for i, r in enumerate(runs[0]['rows']):
        ws = [run['rows'][i]['W'] for run in runs]
        rows.append(dict(r, W=round(float(np.mean(ws)), 4), W_min=min(ws), W_max=max(ws),
                         null_q95=round(float(np.mean([run['rows'][i]['null_q95'] for run in runs])), 4),
                         p_holm=round(float(np.mean([run['rows'][i]['p_holm'] for run in runs])), 4)))
    out['rows'] = rows
    out['importance'] = {o: {f: round(float(np.mean([run['importance'][o][f] for run in runs])), 4)
                             for f in FACTORS} for o in runs[0]['importance']}
    out['importance_seeds'] = [run['importance'] for run in runs]
    out['n_seeds'] = n_seeds
    return out


# ---------------------------------------------------------------- part 3: input streams, checked directly

def input_check(folder, data, split, R=20, seed=2027):
    """Each recorded input stream against the model's own draws of it: the model is run from every recorded state
    with all inputs simulated, and what it generates for each stream is collected. Arrivals: the number per period of
    the day (Poisson test of the recorded total against the model's mean). Service: the requirements of the calls each
    agent starts (two-sample Kolmogorov-Smirnov). Holm across all streams. The logic does not enter: each stream is
    compared as generated, whatever the model then does with it."""
    from scipy import stats as st
    records = data[split]
    cand = load_candidate(folder)
    rng = np.random.default_rng(seed)
    days = len({r['day'] for r in records})
    rec_cnt, mod_cnt = np.zeros(16), np.zeros(16)
    rec_svc = {j: [] for j in ('1', '2', '3')}
    mod_svc = {j: [] for j in ('1', '2', '3')}
    cwd = os.getcwd()
    try:
        os.chdir(cand.folder)
        for rec in records:
            rec_cnt[rec['period']] += len(rec['arrivals'])
            for j in rec_svc:
                rec_svc[j] += list(rec['service'][j])
            for _ in range(R):
                state, fixed = runner._inputs_for(rec, (0, 0), INPUTS)
                o = cand.raw(state, rec['period'], fixed, rng, record=True)
                ev = [tuple(e[:4]) for e in o['events']]
                mod_cnt[rec['period']] += sum(1 for e in ev if e[1] == 'arrive') / R
                dep = {e[2]: e[0] for e in ev if e[1] == 'depart'}
                end = o['state']
                ids = list(end.get('ids', {}).get('servers', []))
                for t0, kind, cid, agent in ev:
                    if kind != 'start':
                        continue
                    if cid in dep:
                        mod_svc[str(agent)].append(dep[cid] - t0)
                    elif cid in ids and end['servers'][ids.index(cid)] is not None:
                        mod_svc[str(agent)].append(end['servers'][ids.index(cid)]['total'])
    finally:
        os.chdir(cwd)
    rows = []
    for p in range(16):
        lam, n = mod_cnt[p], rec_cnt[p]
        if lam > 0:
            pv = min(1.0, 2 * min(st.poisson.cdf(n, lam), st.poisson.sf(n - 1, lam)))
        else:
            pv = 1.0 if n == 0 else 0.0
        rows.append({'stream': f'arrivals, period {p}', 'n_rec': int(n), 'n_model': round(float(lam), 1),
                     'mean_rec': round(n / days / 30.0, 4), 'mean_model': round(lam / days / 30.0, 4), 'p': float(pv)})

    def q(x, k):
        return round(float(np.quantile(x, k)), 3) if len(x) else None

    for j in ('1', '2', '3'):
        a, b = np.array(rec_svc[j]), np.array(mod_svc[j])
        if len(a) and len(b):
            ks = st.ks_2samp(a, b)
            d, pv = float(ks.statistic), float(ks.pvalue)
        else:
            d, pv = float('nan'), 1.0
        rows.append({'stream': f'service, agent {j}', 'n_rec': len(a), 'n_model': len(b),
                     'mean_rec': round(float(a.mean()), 3) if len(a) else None,
                     'mean_model': round(float(b.mean()), 3) if len(b) else None,
                     'median_rec': q(a, .5), 'median_model': q(b, .5), 'q90_rec': q(a, .9), 'q90_model': q(b, .9),
                     'D': round(d, 4), 'p': pv})
    for r, ph in zip(rows, stats.holm([r['p'] for r in rows])):
        r['p_holm'] = round(float(ph), 4)
    return {'R': R, 'rows': rows, 'n_rejected': sum(r['p_holm'] < 0.05 for r in rows)}


def inputs_markdown(res):
    md = ('### Part 3. Input streams, checked directly\n\nEach recorded input stream is compared with what the model '
          f"itself generates for it: the model was run {res['R']} times from every recorded state with all inputs "
          'simulated. Arrivals: the number of calls per period of the day, recorded against the model (Poisson '
          'test). Service: the requirements of the calls each agent starts, recorded against the model (two-sample '
          'Kolmogorov-Smirnov). p-values are Holm-adjusted across all streams. The logic does not enter this part, '
          'so it can be read even when Part 1 shows mismatches.\n\n')
    arr = [r for r in res['rows'] if r['stream'].startswith('arrivals')]
    bad = [r for r in arr if r['p_holm'] < 0.05]
    md += f'**Arrivals:** {len(arr)} periods, {len(bad)} rejected'
    if bad:
        md += ': ' + '; '.join(f"{r['stream']} recorded {r['mean_rec']}/min, model {r['mean_model']}/min "
                               f"(p {r['p_holm']:.3f})" for r in bad)
    md += '.\n\n'
    md += ('| Service stream | Recorded calls | Model calls | Mean (recorded / model) | Median | 90th percentile | '
           'KS D | p-value (Holm) |\n|---|---|---|---|---|---|---|---|\n')
    for r in res['rows']:
        if r['stream'].startswith('service'):
            p = f"**{r['p_holm']:.3f}**" if r['p_holm'] < 0.05 else f"{r['p_holm']:.3f}"
            md += (f"| {r['stream']} | {r['n_rec']} | {r['n_model']} | {r['mean_rec']} / {r['mean_model']} | "
                   f"{r['median_rec']} / {r['median_model']} | {r['q90_rec']} / {r['q90_model']} | {r['D']} | {p} |\n")
    return md + '\n'


# ---------------------------------------------------------------- report

def to_markdown(res, tag):
    multi = res.get('n_seeds', 1) > 1
    days = 'days 1–15' if res['split'] == 'repair' else 'days 16–30 (held out)'
    md = "### Part 2. Input models: subtrace-conditional\n\n"
    md += (f"Test: {res['test']}. Data: {days}, {res['T']} periods. Runs per period and configuration: "
           f"{res['R']}. p-values: {res['null']}; Holm-adjusted across the tested configurations"
           f"{' for each output' if res['test'].startswith('univariate') else ''}.")
    if multi:
        md += f" Values are means over {res['n_seeds']} seeds; the range is in brackets."
    md += '\n\nW measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W ' \
          'stays below 95% of the time when the model is right.\n\n'
    uni = 'mean_pit' in res['rows'][0]
    md += ('| Configuration | Output | W | 95% if correct | p-value (Holm) |' + (' Mean PIT |' if uni else '')
           + '\n|---|---|---|---|---|' + ('---|' if uni else '') + '\n')
    for r in res['rows']:
        w = f"{r['W']:.3f} [{r['W_min']:.3f}–{r['W_max']:.3f}]" if multi else f"{r['W']:.3f}"
        q = '–' if r['null_q95'] != r['null_q95'] else f"{r['null_q95']:.3f}"
        md += (f"| {r['config']} | {r['output']} | {w} | {q} | {r['p_holm']:.3f} |"
               + (f" {r['mean_pit']:.2f} |" if uni else '') + '\n')
    if uni:
        md += '\nMean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; ' \
              'below 0.5, it overpredicts.\n'
    md += '\n**Importance scores** (shares, sum to 1; read with the W values):\n\n'
    md += '| Output | ' + ' | '.join(FACTORS) + ' |\n|' + '---|' * (len(FACTORS) + 1) + '\n'
    for o, d in res['importance'].items():
        md += f'| {o} | ' + ' | '.join(f'{d[f]:.2f}' for f in FACTORS) + ' |\n'
    return md


def append_summary(res, rep, tag, path, split):
    new = not path.exists()
    comps = token_replay.COMPONENTS
    with open(path, 'a', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        if new:
            w.writerow(['tag', 'time', 'split', 'replay_steps', 'replay_mismatch_steps'] +
                       [f'mismatch_{c}' for c in comps] +
                       ['test', 'seeds', 'min_p_holm', 'n_rejected'] +
                       [f'imp_{o}_{x}' for o in OUT_NAMES + ('joint',) for x in FACTORS])
        rp = ([rep['n_steps'], rep['n_mismatch_steps']] + [rep['counts'][c][1] for c in comps]) if rep \
            else [''] * (2 + len(comps))
        if res:
            ps = [r['p_holm'] for r in res['rows']]
            imp = [res['importance'].get(o, {}).get(x, '') for o in OUT_NAMES + ('joint',) for x in FACTORS]
            st = [res['test'], res.get('n_seeds', 1), min(ps), sum(p < 0.05 for p in ps)] + imp
        else:
            st = [''] * (4 + (len(OUT_NAMES) + 1) * len(FACTORS))
        w.writerow([tag, time.strftime('%Y-%m-%d %H:%M'), split] + rp + st)


# ---------------------------------------------------------------- main

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--round', type=int, default=None)
    ap.add_argument('--tag', default=None)
    ap.add_argument('--model', default=CONFIG['builder_folder'], help='folder with sim/ (default: the builder)')
    ap.add_argument('--split', default='repair', choices=['repair', 'certify'])
    ap.add_argument('--only', default=None, choices=['replay', 'subtrace'])
    ap.add_argument('--joint', action='store_true')
    ap.add_argument('--inputs', action='store_true', help='add Part 3: input streams checked directly')
    ap.add_argument('--seeds', type=int, default=1)
    ap.add_argument('--R', type=int, default=100)
    ap.add_argument('--B', type=int, default=100)
    ap.add_argument('--deliver', action='store_true', help="copy report.md to the collector's from_test/")
    ap.add_argument('--overwrite', action='store_true')
    a = ap.parse_args()
    tag = a.tag or (f'round{a.round}' if a.round else time.strftime('check_%Y%m%d_%H%M%S'))
    if a.split == 'certify':
        tag += '' if tag.endswith('_heldout') else '_heldout'
    if a.deliver and a.split == 'certify':
        raise SystemExit('Held-out results are never delivered to the builder.')
    sub, rep = HERE / 'submissions' / tag, HERE / 'reports' / tag
    if (sub.exists() or rep.exists()) and not a.overwrite:
        raise SystemExit(f'{tag} already exists; use a new --round/--tag or --overwrite')
    src = Path(a.model).resolve()
    if not (src / 'sim' / 'simulator.py').exists():
        raise SystemExit(f'No sim/simulator.py in {src}')
    shutil.rmtree(sub, ignore_errors=True)
    shutil.rmtree(rep, ignore_errors=True)
    shutil.copytree(src / 'sim', sub / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
    if (src / 'data').exists():
        shutil.copytree(src / 'data', sub / 'data')
    rep.mkdir(parents=True)
    with open(HERE / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    days = 'days 1–15' if a.split == 'repair' else 'days 16–30 (held out)'
    md = f'## Validation results ({tag})\n\nData: {days}.\n\n'
    out = {'tag': tag, 'model': str(src), 'split': a.split}
    rep_summ, res = None, None
    t0 = time.time()
    c0 = time.process_time()

    if a.only != 'subtrace':
        try:
            rep_summ = run_replay(sub, data, a.split, rep)
            md += token_replay.to_markdown(rep_summ) + '\n'
            out['replay'] = rep_summ
        except Exception:
            out['replay_error'] = traceback.format_exc()
            md += ('### Part 1. Logic: step replay\n\nThe step replay could not run the simulator:\n\n```\n'
                   + traceback.format_exc(limit=4) + '```\n\n')
        out['replay_seconds'] = round(time.time() - t0, 1)
        out['replay_cpu_seconds'] = round(time.process_time() - c0, 1)

    if a.only != 'replay':
        t1 = time.time()
        c1 = time.process_time()
        try:
            res = run_seeds(validate_joint if a.joint else validate, sub, data, a.split, a.R,
                            50 if a.joint else a.B, a.seeds)
            md += to_markdown(res, tag)
            out['subtrace'] = res
        except Exception:
            out['subtrace_error'] = traceback.format_exc()
            md += ('### Part 2. Input models: subtrace-conditional\n\nThe test could not run the simulator:\n\n```\n'
                   + traceback.format_exc(limit=4) + '```\n')
        out['subtrace_seconds'] = round(time.time() - t1, 1)
        out['subtrace_cpu_seconds'] = round(time.process_time() - c1, 1)

    if a.inputs:
        t2 = time.time()
        try:
            ires = input_check(sub, data, a.split)
            md += inputs_markdown(ires)
            out['inputs'] = ires
        except Exception:
            out['inputs_error'] = traceback.format_exc()
            md += ('### Part 3. Input streams, checked directly\n\nThe check could not run the simulator:\n\n```\n'
                   + traceback.format_exc(limit=4) + '```\n')
        out['inputs_seconds'] = round(time.time() - t2, 1)

    out['seconds'] = round(time.time() - t0, 1)
    (rep / 'report.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf8')
    (rep / 'report.md').write_text(md, encoding='utf8')
    if rep_summ is not None or res is not None:
        append_summary(res, rep_summ, tag, HERE / 'reports' / 'summary.csv', a.split)
    if a.deliver:
        fb = Path(CONFIG['deliver_folder'])
        fb.mkdir(exist_ok=True)
        (fb / f'{tag}.md').write_text(md, encoding='utf8')
        print(f'delivered to {fb / (tag + ".md")}')
    print(md)
    print(f"[{out['seconds']} s] report: {rep}")


if __name__ == '__main__':
    main()
