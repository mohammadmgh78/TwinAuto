"""Validation of the builder's simulator (P10-P12): step replay of the logic, subtrace-conditional tests, and (with
--inputs) the input streams checked directly.

Run from the test folder (it holds problem.py, engine/ and data/history.pkl):
  python -I run_test.py --tag round1 --model <folder with sim/> [--split certify] [--inputs] [--only replay]
  (or --parts replay,inputs,subtrace: any of the three parts; --no-tables: the step replay without its tables)

Each run copies the model's sim/ (and data/) into submissions/<tag>/, then
  Part 1: step replay of every real event (engine/replay.py), writes replay_steps.csv;
  Part 2: subtrace-conditional W1 tests for the configurations with at least one simulated input, with the model's own
          fitted parameters; p-values from the exact i.i.d.-uniform null (no refits); Holm per output; the three
          configurations run in parallel processes;
  Part 3 (--inputs): each input stream compared with the model's own draws;
and writes reports/<tag>/report.md and report.json.
"""
import argparse
import csv
import importlib.util
import json
import os
import pickle
import shutil
import sys
import time
import traceback
import types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engine import attribution, runner, stats  # noqa: E402
from engine.replay import Replay  # noqa: E402
import problem as P  # noqa: E402

RP = Replay(P)
AB = bool(getattr(P, 'ABANDON', False))
CONFIG = json.loads((HERE / 'config.json').read_text(encoding='utf8'))
LABELS = ('arrivals', 'service')
FACTORS = ['Arrivals', 'Service', 'Logic']
OUT_NAMES = P.OUT_NAMES
R_DEFAULT = 20          # replications per period and configuration (was 50 until 2026-12-06)


def configs():
    return [(0, 0), (0, 1), (1, 0)]  # full replay (1, 1) is not tested


def config_name(bits):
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
    os.chdir(folder)
    sys.path.insert(0, str(folder / 'sim'))
    try:
        mod = _import(folder / 'sim' / 'simulator.py', f'cand_sim_{abs(hash(str(folder)))}')
    finally:
        os.chdir(cwd)

    def simulate_period(state, period, fixed, model, rng):
        """The candidate with its own fitted parameters (`model` is not used)."""
        out = mod.simulate_period(state, period, fixed, rng)
        return {'y': tuple(float('nan') if v is None else float(v) for v in out['y'])}

    return types.SimpleNamespace(simulate_period=simulate_period, raw=mod.simulate_period, folder=folder)


# ---------------------------------------------------------------- part 1: step replay

def run_replay(folder, data, split, rep_dir):
    cand = load_candidate(folder)
    cwd = os.getcwd()
    try:
        os.chdir(cand.folder)
        summ, steps = RP.run(cand.raw, data[split])
    finally:
        os.chdir(cwd)
    with open(rep_dir / 'replay_steps.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['day', 'period', 'time', 'real_starts', 'model_starts', 'blame', 'detail'])
        for st in steps:
            w.writerow([st['day'], st['period'], st['time'], st['real_start'], st.get('model_start'),
                        '|'.join(st['blame']), st['detail']])
    return summ


# ---------------------------------------------------------------- part 2: subtrace-conditional tests

def _config_worker(folder, records, bits, R, seed):
    """One configuration in its own process: R runs per recorded period."""
    cand = load_candidate(folder)
    rng = np.random.default_rng(seed)
    cwd = os.getcwd()
    try:
        os.chdir(cand.folder)
        return runner.run_config(cand, records, bits, R, rng, P.STATIONS, AB)
    finally:
        os.chdir(cwd)


def validate(folder, data, split, R, B, seed):
    records = data[split]
    rng = np.random.default_rng(seed)
    note = 'exact i.i.d.-uniform null'
    y = np.array([r['y'] for r in records], dtype=float)
    rows, boot = [], {k: {} for k in range(len(OUT_NAMES))}
    cfgs = configs()
    with ProcessPoolExecutor(max_workers=len(cfgs)) as ex:
        futs = [ex.submit(_config_worker, str(folder), records, bits, R, seed + 1 + i) for i, bits in enumerate(cfgs)]
        all_reps = [f.result() for f in futs]
    for bits, reps in zip(cfgs, all_reps):
        for k in range(len(OUT_NAMES)):
            u = stats.randomized_pit(reps[:, :, k], y[:, k], rng)
            w = stats.w1_uniform(u)
            p = stats.pvalue(w, len(u))
            q95 = float(np.quantile(stats.null_w1(len(u)), 0.95))
            boot[k][bits] = attribution.bootstrap_w(reps[:, :, k], y[:, k], B, rng)
            rows.append({'config': config_name(bits), 'bits': list(bits), 'output': OUT_NAMES[k],
                         'W': round(w, 4), 'null_q95': round(q95, 4), 'p': float(p),
                         'mean_pit': round(float(np.nanmean(u)), 3)})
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


def to_markdown(res):
    days = 'days 1–15' if res['split'] == 'repair' else 'days 16–30 (held out)'
    md = "### Part 2. Input models: subtrace-conditional\n\n"
    md += (f"Test: {res['test']}. Data: {days}, {res['T']} periods. Runs per period and configuration: {res['R']}. "
           f"p-values: {res['null']}; Holm-adjusted across the tested configurations for each output.")
    md += ('\n\nW measures how far the PIT values are from uniform. Compare it with "95% if correct", the value W '
           'stays below 95% of the time when the model is right.\n\n')
    md += '| Configuration | Output | W | 95% if correct | p-value (Holm) | Mean PIT |\n|---|---|---|---|---|---|\n'
    for r in res['rows']:
        p = f"**{r['p_holm']:.3f}**" if r['p_holm'] < 0.05 else f"{r['p_holm']:.3f}"
        md += f"| {r['config']} | {r['output']} | {r['W']:.3f} | {r['null_q95']:.3f} | {p} | {r['mean_pit']:.2f} |\n"
    md += ('\nMean PIT: about 0.5 if the model is right; above 0.5, the model underpredicts that output; below 0.5, '
           'it overpredicts.\n\n**Importance scores** (shares, sum to 1; read with the W values):\n\n')
    md += '| Output | ' + ' | '.join(FACTORS) + ' |\n|' + '---|' * (len(FACTORS) + 1) + '\n'
    for o, d in res['importance'].items():
        md += f'| {o} | ' + ' | '.join(f'{d[f]:.2f}' for f in FACTORS) + ' |\n'
    return md


# ---------------------------------------------------------------- part 3: input streams, checked directly

def _model_draws(cand, records, R, rng):
    """Run the model from every recorded state with all inputs simulated; collect what it generates."""
    arr_cnt = np.zeros(16)
    gaps, attrs, svc = [], [], {}
    cwd = os.getcwd()
    try:
        os.chdir(cand.folder)
        for rec in records:
            for _ in range(R):
                state, fixed = runner.inputs_for(rec, (0, 0), P.STATIONS, AB)
                o = cand.raw(state, rec['period'], fixed, rng, record=True)
                ev = [tuple(e[:4]) for e in o['events']]
                arr = (o.get('inputs') or {}).get('arrivals')
                if arr is None:
                    arr = [{'t': e[0], 'id': e[2]} for e in ev if e[1] == 'arrive']
                ts = sorted(float(a['t']) for a in arr)
                arr_cnt[rec['period']] += len(ts) / R
                gaps += list(np.diff(ts))
                att = {a['id']: a.get(P.ATTR) for a in arr}
                attrs += [a.get(P.ATTR) for a in arr]
                for k in P.STATIONS:
                    for c in state[k]:
                        att[c['id']] = c.get(P.ATTR)
                for s in state['servers']:
                    if s is not None:
                        att[s['id']] = s.get(P.ATTR)
                dep = {(cid, srv): t0 for t0, kind, cid, srv in ev if kind == 'depart'}
                end = o['state']
                ids = [None if s is None else s.get('id') for s in end.get('servers', [])]
                for t0, kind, cid, srv in ev:
                    if kind != 'start':
                        continue
                    if (cid, srv) in dep:
                        x = dep[(cid, srv)] - t0
                    elif cid in ids and end['servers'][ids.index(cid)] is not None:
                        x = end['servers'][ids.index(cid)].get('total')
                    else:
                        continue
                    if x is not None:
                        svc.setdefault(int(srv), []).append((att.get(cid), float(x)))
    finally:
        os.chdir(cwd)
    return arr_cnt, gaps, attrs, svc


def input_check(folder, data, split, R=20, seed=2027):
    from scipy import stats as st
    records = data[split]
    cand = load_candidate(folder)
    rng = np.random.default_rng(seed)
    days = len({r['day'] for r in records})
    rec_cnt = np.zeros(16)
    rec_gaps, rec_attrs, rec_svc = [], [], {}
    for rec in records:
        ts = sorted(a['t'] for a in rec['arrivals'])
        rec_cnt[rec['period']] += len(ts)
        rec_gaps += list(np.diff(ts))
        rec_attrs += [a.get(P.ATTR) for a in rec['arrivals']]
        for s in rec['starts']:
            rec_svc.setdefault(s['server'], []).append((s.get(P.ATTR), float(s['service'])))
    mod_cnt, mod_gaps, mod_attrs, mod_svc = _model_draws(cand, records, R, rng)
    rows = []
    for p in range(16):
        lam, n = mod_cnt[p], rec_cnt[p]
        pv = min(1.0, 2 * min(st.poisson.cdf(n, lam), st.poisson.sf(n - 1, lam))) if lam > 0 else float(n == 0)
        rows.append({'stream': f'arrivals, period {p}', 'kind': 'count', 'n_rec': int(n),
                     'n_model': round(float(lam), 1), 'mean_rec': round(n / days / 30.0, 4),
                     'mean_model': round(lam / days / 30.0, 4), 'p': float(pv)})

    def q(x, k):
        return round(float(np.quantile(x, k)), 3) if len(x) else None

    def ks(name, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if len(a) >= 5 and len(b) >= 5:
            k = st.ks_2samp(a, b)
            d, pv = float(k.statistic), float(k.pvalue)
        else:
            d, pv = float('nan'), 1.0
        rows.append({'stream': name, 'kind': 'ks', 'n_rec': len(a), 'n_model': len(b),
                     'mean_rec': round(float(a.mean()), 3) if len(a) else None,
                     'mean_model': round(float(b.mean()), 3) if len(b) else None,
                     'median_rec': q(a, .5), 'median_model': q(b, .5), 'q10_rec': q(a, .1), 'q10_model': q(b, .1),
                     'q90_rec': q(a, .9), 'q90_model': q(b, .9), 'D': round(d, 4), 'p': pv})

    ks('arrivals: gap between consecutive arrivals in a period (min)', rec_gaps, mod_gaps)
    if P.ATTR_VALUES:
        vals = list(P.ATTR_VALUES)
        a = np.array([sum(x == v for x in rec_attrs) for v in vals], float)
        b = np.array([sum(x == v for x in mod_attrs) for v in vals], float)
        pv = 1.0
        if b.sum() > 0 and a.sum() > 0:
            exp = b / b.sum() * a.sum()
            ok = exp > 0
            if ok.sum() > 1:
                pv = float(st.chisquare(a[ok], exp[ok] * a[ok].sum() / exp[ok].sum()).pvalue)
        rows.append({'stream': f'arrivals: {P.ATTR}', 'kind': 'share',
                     'share_rec': {v: round(x / max(a.sum(), 1), 3) for v, x in zip(vals, a)},
                     'share_model': {v: round(x / max(b.sum(), 1), 3) for v, x in zip(vals, b)},
                     'n_rec': int(a.sum()), 'n_model': int(b.sum()), 'p': pv})
    elif P.ATTR:
        ks(f'arrivals: {P.ATTR}', [x for x in rec_attrs if x is not None], [x for x in mod_attrs if x is not None])
    for j in range(1, P.N + 1):
        ra, mb = rec_svc.get(j, []), mod_svc.get(j, [])
        ks(f'service, {P.SERVER_NAMES[j]}', [x for _, x in ra], [x for _, x in mb])
        groups = sorted({P.service_group(j, g) for g, _ in ra})
        if len(groups) > 1:
            for g in groups:
                a = [x for at, x in ra if P.service_group(j, at) == g]
                b = [x for at, x in mb if at is not None and P.service_group(j, at) == g]
                if len(a) >= 20:
                    ks(f'service, {P.SERVER_NAMES[j]}, {g}', a, b)
    for r, ph in zip(rows, stats.holm([r['p'] for r in rows])):
        r['p_holm'] = round(float(ph), 4)
    return {'R': R, 'rows': rows, 'n_rejected': sum(r['p_holm'] < 0.05 for r in rows)}


def inputs_markdown(res):
    md = ('### Part 3. Input streams, checked directly\n\nEach recorded input stream is compared with what the model '
          f"itself generates for it: the model was run {res['R']} times from every recorded state with all inputs "
          'simulated. Arrivals: the number per period of the day (Poisson test), the gaps between consecutive '
          f'arrivals within a period{(" and the " + P.ATTR + " of the " + P.JOBS) if P.ATTR else ""}; service: the '
          f'requirements of the {P.JOBS} '
          'each server starts, all together and by group (two-sample Kolmogorov-Smirnov). p-values are Holm-adjusted '
          'across all streams. The logic does not enter this part, so it can be read even when Part 1 shows '
          'mismatches.' + (f' Patience is not compared here: it is recorded only for the {P.JOBS} who '
                           f'{getattr(P, "ABANDON_VERB", "abandon")}.' if AB else '') + '\n\n')
    arr = [r for r in res['rows'] if r['stream'].startswith('arrivals, period')]
    bad = [r for r in arr if r['p_holm'] < 0.05]
    md += f'**Arrivals per period:** {len(arr)} periods, {len(bad)} rejected'
    if bad:
        md += ': ' + '; '.join(f"{r['stream']} recorded {r['mean_rec']}/min, model {r['mean_model']}/min "
                               f"(p {r['p_holm']:.3f})" for r in bad)
    md += '.\n\n'
    for r in res['rows']:
        if r.get('kind') == 'share':
            p = f"**{r['p_holm']:.3f}**" if r['p_holm'] < 0.05 else f"{r['p_holm']:.3f}"
            md += (f"**{r['stream']}:** recorded shares {r['share_rec']}, model {r['share_model']}; chi-square "
                   f"p-value (Holm) {p}.\n\n")
    md += ('| Stream | Recorded | Model | Mean (recorded / model) | 10th percentile | Median | 90th percentile | '
           'KS D | p-value (Holm) |\n|---|---|---|---|---|---|---|---|---|\n')
    for r in res['rows']:
        if r.get('kind') == 'ks':
            p = f"**{r['p_holm']:.3f}**" if r['p_holm'] < 0.05 else f"{r['p_holm']:.3f}"
            md += (f"| {r['stream']} | {r['n_rec']} | {r['n_model']} | {r['mean_rec']} / {r['mean_model']} | "
                   f"{r['q10_rec']} / {r['q10_model']} | {r['median_rec']} / {r['median_model']} | "
                   f"{r['q90_rec']} / {r['q90_model']} | {r['D']} | {p} |\n")
    return md + '\n'


# ---------------------------------------------------------------- main

def append_summary(res, rep, tag, path, split):
    new = not path.exists()
    with open(path, 'a', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        if new:
            w.writerow(['tag', 'time', 'split', 'replay_steps', 'replay_mismatch_steps'] +
                       [f'mismatch_{c}' for c in RP.COMP] + ['min_p_holm', 'n_rejected'])
        rp = ([rep['n_steps'], rep['n_mismatch_steps']] + [rep['counts'][c][1] for c in RP.COMP]) if rep \
            else [''] * (2 + len(RP.COMP))
        st = [min(r['p_holm'] for r in res['rows']), sum(r['p_holm'] < 0.05 for r in res['rows'])] if res else ['', '']
        w.writerow([tag, time.strftime('%Y-%m-%d %H:%M'), split] + rp + st)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', required=True)
    ap.add_argument('--model', required=True, help='folder with sim/')
    ap.add_argument('--split', default='repair', choices=['repair', 'certify'])
    ap.add_argument('--only', default=None, choices=['replay', 'subtrace'])
    ap.add_argument('--inputs', action='store_true', help='add Part 3: input streams checked directly')
    ap.add_argument('--parts', default=None, help='comma list of replay,inputs,subtrace (overrides --only/--inputs)')
    ap.add_argument('--no-tables', action='store_true', help='step replay: counts and examples only, no tables')
    ap.add_argument('--full-state', action='store_true', help='step replay: also compare the times of every waiting job (two-stage arm, 2026-12-11)')
    ap.add_argument('--R', type=int, default=R_DEFAULT)
    ap.add_argument('--B', type=int, default=50)
    ap.add_argument('--overwrite', action='store_true')
    a = ap.parse_args()
    RP.FULL_STATE = a.full_state
    if a.parts:
        parts = set(a.parts.split(','))
        if parts - {'replay', 'inputs', 'subtrace'}:
            raise SystemExit(f'unknown part in --parts {a.parts}')
    else:
        parts = ({'replay', 'subtrace'} - ({'subtrace'} if a.only == 'replay' else {'replay'} if a.only == 'subtrace'
                                           else set())) | ({'inputs'} if a.inputs else set())
    tag = a.tag + ('_heldout' if a.split == 'certify' and not a.tag.endswith('_heldout') else '')
    sub, rep = HERE / 'submissions' / tag, HERE / 'reports' / tag
    if (sub.exists() or rep.exists()) and not a.overwrite:
        raise SystemExit(f'{tag} already exists; use --overwrite')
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
    t0, c0 = time.time(), time.process_time()
    if 'replay' in parts:
        try:
            rep_summ = run_replay(sub, data, a.split, rep)
            md += RP.to_markdown(rep_summ, tables=not a.no_tables) + '\n'
            out['replay'] = rep_summ
        except Exception:
            out['replay_error'] = traceback.format_exc()
            md += ('### Part 1. Logic: step replay\n\nThe step replay could not run the simulator:\n\n```\n'
                   + traceback.format_exc(limit=4) + '```\n\n')
        out['replay_seconds'] = round(time.time() - t0, 1)
        out['replay_cpu_seconds'] = round(time.process_time() - c0, 1)
    if 'subtrace' in parts:
        t1, c1 = time.time(), time.process_time()
        try:
            res = validate(sub, data, a.split, a.R, a.B, 2026)
            md += to_markdown(res)
            out['subtrace'] = res
        except Exception:
            out['subtrace_error'] = traceback.format_exc()
            md += ('### Part 2. Input models: subtrace-conditional\n\nThe test could not run the simulator:\n\n```\n'
                   + traceback.format_exc(limit=4) + '```\n')
        out['subtrace_seconds'] = round(time.time() - t1, 1)
        out['subtrace_cpu_seconds'] = round(time.process_time() - c1, 1)
    if 'inputs' in parts:
        t2 = time.time()
        try:
            ires = input_check(sub, data, a.split)
            md += '\n' + inputs_markdown(ires)
            out['inputs'] = ires
        except Exception:
            out['inputs_error'] = traceback.format_exc()
            md += ('\n### Part 3. Input streams, checked directly\n\nThe check could not run the simulator:\n\n```\n'
                   + traceback.format_exc(limit=4) + '```\n')
        out['inputs_seconds'] = round(time.time() - t2, 1)
    out['seconds'] = round(time.time() - t0, 1)
    (rep / 'report.json').write_text(json.dumps(out, indent=1, default=str), encoding='utf8')
    (rep / 'report.md').write_text(md, encoding='utf8')
    if rep_summ is not None or res is not None:
        append_summary(res, rep_summ, tag, HERE / 'reports' / 'summary.csv', a.split)
    print(md)
    print(f"[{out['seconds']} s] report: {rep}")


if __name__ == '__main__':
    main()
