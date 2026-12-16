"""Real-data figures for extension/results_p01.md, from extension/p01_results/*.json.

Every number comes from p01_experiments.py: step replay and subtrace-conditional tests run on P01
(days 1-15) for simulators with planted faults written by us. No agents are involved.

Run from the TwinAuto folder:  python -I extension/make_figures_p01.py
"""
import json
import pickle
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_figures as mf  # noqa: E402  (palette, style, F1, F3, F4)

ROOT = mf.ROOT
RES = ROOT / 'extension' / 'p01_results'
OUT = ROOT / 'extension' / 'figures_p01'
OUT.mkdir(exist_ok=True)
mf.OUT = OUT
SUITE = __import__('p01_experiments').SUITE
LOGIC = ['L1_cap7', 'L1_waiting', 'L2_lifo', 'L2_s2lifo', 'L3_minwait2', 'L3_nojoin', 'L4_thr5', 'L4_thr2',
         'T_s2slow', 'T_elapsed', 'B_drop', 'B_balkq']
CLASSES = ['L1', 'L2', 'L3', 'L4', 'timing', 'bookkeeping']
CNAME = {'L1': 'L1 admission', 'L2': 'L2 discipline', 'L3': 'L3 Server 1', 'L4': 'L4 Server 2',
         'timing': 'timing', 'bookkeeping': 'bookkeeping'}
INK, INK2, MUTED, GRID = mf.INK, mf.INK2, mf.MUTED, mf.GRID
BLUE, ORANGE, AQUA, RED, REAL = mf.BLUE, mf.ORANGE, mf.AQUA, mf.RED, mf.REAL


def res(name):
    return json.loads((RES / f'{name}.json').read_text())


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=170, bbox_inches='tight')
    plt.close(fig)
    print('wrote', OUT / f'{name}.png')


def rows(name):
    return {(r['config'], r['output']): r for r in res(name)['subtrace']['rows']}


# ---------------------------------------------------------------- F2 why separate

def f2():
    import importlib.util
    r = res('C_thr5_comp')
    sub = rows('C_thr5_comp')
    spec = importlib.util.spec_from_file_location('sim', ROOT / 'extension/p01_runs/C_thr5_comp/sim/simulator.py')
    # PIT histogram of y1, all simulated: recompute with the stored candidate (R = 100, exact null)
    sys.path.insert(0, str(ROOT / 'runs/P01_full/test'))
    from engine import runner, stats
    import types
    sim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sim)
    data = pickle.load(open(ROOT / 'runs/P01_full/test/data/history.pkl', 'rb'))['repair']
    y = np.array([d['y'] for d in data])
    cand = types.SimpleNamespace(simulate_period=lambda st, p, fx, m, rng: {
        'y': tuple(float('nan') if v is None else float(v) for v in sim.simulate_period(st, p, fx, rng)['y'])})
    rng = np.random.default_rng(3)
    out = runner.run_config(cand, data, (0, 0), 100, None, rng)
    u1 = stats.randomized_pit(out['reps'][:, :, 0], y[:, 0], rng)
    u2 = stats.randomized_pit(out['reps'][:, :, 1], y[:, 1], rng)

    fig, axes = plt.subplots(1, 4, figsize=(14, 3.2), gridspec_kw={'wspace': 0.42, 'width_ratios': [1, 1, 0.9, 1.15]})
    for ax, u, k, col in ((axes[0], u1, 'y1', BLUE), (axes[1], u2, 'y2', BLUE)):
        rr = sub[('all simulated', k)]
        ax.hist(u, bins=10, range=(0, 1), color=col, ec='white', lw=2)
        ax.axhline(len(u) / 10, color=INK2, lw=1, ls=(0, (3, 2)))
        verdict = 'passes' if rr['p_holm'] >= 0.05 else 'rejects'
        ax.set_title(f"{'(a)' if k == 'y1' else '(b)'} {k}, all inputs simulated: {verdict}", fontsize=9.5)
        ax.text(0.02, 0.97, f"W = {rr['W']:.3f} (95% if correct: {rr['null_q95']:.3f})\nHolm p = {rr['p_holm']:.3f}",
                transform=ax.transAxes, va='top', fontsize=7.8, color=INK2)
        ax.set_xlabel('PIT of the observed output')
        ax.set_ylim(0, max(np.histogram(u, 10, (0, 1))[0]) * 1.35)
    axes[0].set_ylabel('periods (240)')
    axes[0].set_xlabel('PIT of mean time in system')
    axes[1].set_xlabel('PIT of Server 2 utilization')
    ax = axes[2]
    imp = r['subtrace']['importance']
    factors = ['Arrivals', 'Service', 'Logic']
    x = np.arange(3)
    for off, out, col in ((-0.19, 'y1', AQUA), (0.19, 'y2', mf.VIOLET)):
        v = [imp[out][f] for f in factors]
        ax.bar(x + off, v, 0.36, color=col, label=out)
        for xi, vi in zip(x + off, v):
            ax.text(xi, vi + 0.02, f'{vi:.2f}', ha='center', fontsize=7.5)
    ax.set_xticks(x)
    ax.set_xticklabels(factors)
    ax.set_ylim(0, 1.05)
    ax.legend(loc='upper left', fontsize=8)
    ax.set_ylabel('importance share')
    ax.set_title('(c) Output-level attribution', fontsize=9.5)
    ax = axes[3]
    counts = r['replay']['summary']['counts']
    vals = [counts[c][1] for c in CLASSES]
    ax.barh([CNAME[c] for c in CLASSES][::-1], vals[::-1], color=[RED if v else GRID for v in vals[::-1]], height=0.55)
    for i, v in enumerate(vals[::-1]):
        ax.text(v + 15, i, str(v), va='center', fontsize=8, color=INK)
    ax.set_xlim(0, max(vals) * 1.25)
    ax.set_xlabel('step-replay mismatches (9,052 steps)')
    ax.set_title('(d) Step replay', fontsize=9.5)
    fig.suptitle('Threshold 5 (true 3), compensated by arrival rates ×1.15 and service times ×0.8',
                 x=0.06, ha='left', fontsize=10, weight='bold', y=1.06)
    save(fig, 'F2_why_separate')


# ---------------------------------------------------------------- F5 localization accuracy

def f5():
    n = len(LOGIC)
    a = np.zeros((n, len(CLASSES)))
    b = np.zeros((n, 3))
    for i, name in enumerate(LOGIC):
        counts = res(name)['replay']['summary']['counts']
        tot = sum(counts[c][1] for c in CLASSES)
        a[i] = [counts[c][1] / tot if tot else 0 for c in CLASSES]
        imp = res(name)['subtrace']['importance']
        b[i] = [np.mean([imp[o][f] for o in ('y1', 'y2')]) for f in ('Arrivals', 'Service', 'Logic')]
    labels = [f"{SUITE[nm][2]}" for nm in LOGIC]
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={'width_ratios': [1.6, 0.9], 'wspace': 0.08})
    for ax, m, xl, title in ((axes[0], a, [CNAME[c] for c in CLASSES], '(a) Step replay: share of mismatches by component'),
                             (axes[1], b, ['Arrivals', 'Service', 'Logic'], '(b) Output-level importance (mean of y1, y2)')):
        ax.imshow(m, cmap='Blues', vmin=0, vmax=1, aspect='auto')
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                if m[i, j] >= 0.005:
                    ax.text(j, i, f'{m[i, j]:.2f}', ha='center', va='center', fontsize=7.2,
                            color='white' if m[i, j] > 0.55 else INK)
        ax.set_xticks(range(len(xl)))
        ax.set_xticklabels(xl, rotation=30, ha='right')
        ax.set_title(title, fontsize=9.5)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
    axes[0].set_yticks(range(n))
    axes[0].set_yticklabels([f'{SUITE[nm][0]:<11} {lab}' for nm, lab in zip(LOGIC, labels)], fontsize=7.8)
    axes[1].set_yticks([])
    for i, name in enumerate(LOGIC):
        nrej = sum(r['p_holm'] < 0.05 for r in res(name)['subtrace']['rows'])
        axes[1].text(2.62, i, 'no test rejects' if nrej == 0 else f'{nrej}/6 tests reject', va='center',
                     fontsize=7.5, color=RED if nrej == 0 else INK2, weight='bold' if nrej == 0 else 'normal')
    for ax, m in ((axes[0], a), (axes[1], b)):
        for i, nm in enumerate(LOGIC):
            if nm != LOGIC[-1] and SUITE[LOGIC[i + 1]][0] != SUITE[nm][0]:
                ax.axhline(i + 0.5, color='white', lw=2.5)
    fig.suptitle('Planted logic faults in P01 (one per simulator, days 1–15)', x=0.02, ha='left', fontsize=10,
                 weight='bold', y=0.99)
    save(fig, 'F5_localization_accuracy')


# ---------------------------------------------------------------- F6 attribution after stage 1

def f6():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), sharey=True, gridspec_kw={'wspace': 0.12})
    factors = ['Arrivals', 'Service', 'Logic']
    x = np.arange(3)
    for ax, out in zip(axes, ('y1', 'y2')):
        before = [res('I_svc_thr5')['subtrace']['importance'][out][f] for f in factors]
        after = [res('I_svc')['subtrace']['importance'][out][f] for f in factors]
        ax.bar(x - 0.19, before, 0.36, color=ORANGE, label='logic fault present (threshold 5)')
        ax.bar(x + 0.19, after, 0.36, color=BLUE, label='logic correct (as after stage 1)')
        for xi, v in list(zip(x - 0.19, before)) + list(zip(x + 0.19, after)):
            ax.text(xi, v + 0.02, f'{v:.2f}', ha='center', fontsize=8, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels(factors)
        ax.set_ylim(0, 1.15)
        ax.set_title(f'importance for {out}', fontsize=9.5)
    axes[0].set_ylabel('importance share')
    axes[0].legend(loc='upper left', bbox_to_anchor=(0, -0.14), ncol=2, fontsize=8)
    fig.suptitle('Stage 2 attribution when the service model is 25% too long',
                 x=0.06, ha='left', fontsize=10, weight='bold', y=1.04)
    save(fig, 'F6_attribution_after_stage1')


# ---------------------------------------------------------------- F9 random decisions

def f9():
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3), sharey=True, gridspec_kw={'wspace': 0.12})
    for ax, name, col, title in ((axes[0], 'correct', BLUE, 'correct Server 2 rule'),
                                 (axes[1], 'R_s2random', RED, 'Server 2 starts w.p. 0.7 when 2+ wait')):
        d = res(name)['decision_pit']
        ax.hist(d['pits'], bins=10, range=(0, 1), color=col, ec='white', lw=2)
        ax.axhline(d['n'] / 10, color=INK2, lw=1, ls=(0, (3, 2)))
        ax.set_title(f"{title}\nW = {d['W']:.4f}  (95% if correct: {d['null_q95']:.4f})", fontsize=9)
        ax.set_xlabel('per-decision randomized PIT')
    axes[0].set_ylabel('Server 2 decisions')
    fig.suptitle('Per-decision test on P01: 6,425 real Server 2 decision points, 30 hot starts each',
                 x=0.06, ha='left', fontsize=10, weight='bold', y=1.05)
    save(fig, 'F9_random_decisions')


# ---------------------------------------------------------------- F10 detection by days of history

def f10():
    """How much history step replay needs: periods (30 min) until the first mismatch, and until the
    right component leads the mismatch counts and stays in the lead."""
    first, settled = {}, {}
    for name in LOGIC:
        bp = res(name)['replay']['mismatches_by_period']
        cum = {c: 0 for c in CLASSES}
        f = s = None
        for gp in range(240):
            for c in CLASSES:
                cum[c] += bp.get(c, {}).get(str(gp), 0)
            tot = sum(cum.values())
            if tot and f is None:
                f = gp + 1
            ok = tot and max(cum, key=cum.get) == SUITE[name][0]
            if ok and s is None:
                s = gp + 1
            if not ok:
                s = None
        first[name], settled[name] = f, s
    hours = np.arange(1, 241) / 2
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.4), gridspec_kw={'wspace': 0.62, 'width_ratios': [1, 1.25]})
    ax = axes[0]
    for d, col, lab, ls in ((first, REAL, 'detected (a mismatch seen)', '-'),
                            (settled, BLUE, 'right component leads from then on', (0, (4, 2)))):
        frac = [np.mean([d[nm] is not None and d[nm] <= k for nm in LOGIC]) for k in range(1, 241)]
        ax.step(hours, frac, where='post', color=col, lw=2, ls=ls, label=lab)
    ax.set_xscale('log')
    ax.set_xticks([0.5, 1, 2, 4, 8, 16, 40, 120])
    ax.set_xticklabels(['0.5', '1', '2', '4', '8\n(1 day)', '16', '40', '120\n(15 days)'])
    ax.set_xlim(0.45, 125)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel('hours of history replayed')
    ax.set_ylabel(f'fraction of the {len(LOGIC)} planted faults')
    ax.legend(loc='lower right', fontsize=8)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_title('(a) History needed', fontsize=9.5)
    ax = axes[1]
    names = sorted(LOGIC, key=lambda nm: (first[nm], nm))
    ax.barh([SUITE[nm][2] for nm in names][::-1], [first[nm] / 2 for nm in names][::-1], color=BLUE, height=0.55)
    for i, nm in enumerate(names[::-1]):
        ax.text(first[nm] / 2 + 0.05, i, f'{first[nm] / 2:g} h', va='center', fontsize=7.5)
    ax.set_xlim(0, 3.2)
    ax.set_xlabel('hours of history until the first mismatch')
    ax.tick_params(axis='y', labelsize=7.5)
    ax.set_title('(b) First mismatch, per fault', fontsize=9.5)
    save(fig, 'F10_history_needed')


# ---------------------------------------------------------------- agent experiment (F7, F8, F11)

AGENTS = ROOT / 'results' / 'agent_runs_p01f'
PREFIX, SUFFIX = 'P01F', ''


def use_collector_design():
    """Point the agent figures at the three-agent (collector, builder, test) experiment."""
    global AGENTS, PREFIX, SUFFIX
    AGENTS, PREFIX, SUFFIX = ROOT / 'results' / 'agent_runs_p01c', 'P01C', '_collector'


def round_cost(r, key):
    """Cost of one round: the builder alone (two-agent design) or collector + builder."""
    return sum((r[w].get(key) or 0) for w in ('agent', 'collector', 'builder') if w in r)
ARMS = (('output', ORANGE, 'output-level feedback only'), ('replay', BLUE, 'output-level + step replay'))


def agent_runs(arm):
    runs = []
    for d in sorted(AGENTS.glob(f'{PREFIX}_{arm}_rep*')):
        if (d / 'rounds.json').exists():
            h = json.loads((d / 'heldout.json').read_text()) if (d / 'heldout.json').exists() else None
            runs.append({'name': d.name, 'rounds': json.loads((d / 'rounds.json').read_text()), 'heldout': h})
    return runs


def wilson(k, n, z=1.96):
    if n == 0:
        return 0, 0
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0, c - h), min(1, c + h)


def f7():
    max_r = 5
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 3.6), gridspec_kw={'wspace': 0.3})
    ax = axes[0]
    for i, (arm, col, lab) in enumerate(ARMS):
        runs = agent_runs(arm)
        n = len(runs)
        first_pass = [next((r['round'] for r in run['rounds'] if r['score']['passed']), None) for run in runs]
        ks = np.arange(1, max_r + 1)
        cnt = np.array([sum(fp is not None and fp <= k for fp in first_pass) for k in ks])
        frac = cnt / n
        lo, hi = zip(*[wilson(int(c), n) for c in cnt])
        off = -0.07 if i == 0 else 0.07
        ax.errorbar(ks + off, frac, yerr=[frac - np.array(lo), np.array(hi) - frac], color=col, lw=2,
                    marker='o', ms=6, mec='white', mew=1.5, capsize=3, elinewidth=1, label=f'{lab} (n = {n})')
        for k, c in zip(ks, cnt):
            if k <= 3:
                ax.text(k + off * 3.2, c / n + (0.05 if i else -0.08), f'{c}/{n}', color=col, fontsize=7.5,
                        ha='center')
    ax.set_xticks(range(1, max_r + 1))
    ax.set_xlabel('round (1 = first build)')
    ax.set_ylabel(f"fraction of {'pipelines' if SUFFIX else 'agents'} passing")
    ax.set_ylim(-0.12, 1.12)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.legend(loc='lower right', fontsize=8)
    ax.set_title(f"(a) {'Pipelines' if SUFFIX else 'Agents'} passing both stages on days 1–15 (bars: Wilson 95%)", fontsize=9.5)
    ax = axes[1]
    for i, (arm, col, lab) in enumerate(ARMS):
        paths = {}
        for run in agent_runs(arm):
            key = tuple((r['round'], r['score']['mismatch_steps']) for r in run['rounds'])
            paths[key] = paths.get(key, 0) + 1
        for j, (key, c) in enumerate(sorted(paths.items(), key=lambda kv: -kv[1])):
            ks = [k for k, _ in key]
            ms = [(m if m is not None else np.nan) + 1 for _, m in key]
            off = (i - 0.5) * 0.08 + j * 0.03
            ax.plot(np.array(ks) + off, ms, color=col, lw=1.2 + 0.5 * c, marker='o', ms=5, mec='white', mew=1)
            ax.text(ks[-1] + off + 0.06, ms[-1] * (1.5 if i else 0.6), f'{c} {("pipeline" if SUFFIX else "agent")}{"s" if c > 1 else ""}',
                    color=col, fontsize=7.5, va='center')
    last = max(r['round'] for arm, _, _ in ARMS for run in agent_runs(arm) for r in run['rounds'])
    ax.set_yscale('log')
    ax.set_xticks(range(1, last + 1))
    ax.set_xlim(0.8, last + 0.75)
    ax.set_xlabel('round')
    ax.set_ylabel('step-replay mismatch steps + 1 (log)')
    unit = 'pipelines' if SUFFIX else 'agents'
    ax.set_title(f'(b) Logic mismatches per round (line width: number of {unit})', fontsize=9.5)
    for arm, col, lab in ARMS:
        ax.plot([], [], color=col, lw=2, label=lab)
    ax.legend(loc='center right', fontsize=8)
    save(fig, 'F7_repair_curves' + SUFFIX)


def f8():
    fig, ax = plt.subplots(figsize=(7.4, 4))
    for i, (arm, col, lab) in enumerate(ARMS):
        pts = {}
        for run in agent_runs(arm):
            h = run['heldout']
            if h:
                key = (round(h['max_W_ratio'], 3), round(float(np.mean(h['crps_ratio'])), 4))
                pts[key] = pts.get(key, 0) + 1
        for (x, y_), c in pts.items():
            yo = y_ + (0.0004 if i else -0.0004)
            ax.scatter([x], [yo], s=40 + 40 * c, color=col, ec='white', lw=1.5, zorder=3)
            ax.text(x + 0.012, yo, f'×{c}', fontsize=7.5, color=col, va='center')
        ax.scatter([], [], s=60, color=col, label=lab)
    tm = Path('C:/TwinAutoRuns/P01F_test/reports/truemodel_heldout/report.json')
    if tm.exists():
        rows_ = json.loads(tm.read_text(encoding='utf8'))['subtrace']['rows']
        ax.scatter([max(r['W'] / r['null_q95'] for r in rows_)], [1.0], s=170, marker='*', color=INK, zorder=4,
                   label='true model (reference)')
    ax.axvline(1, color=INK2, lw=1, ls=(0, (3, 2)))
    ax.axhline(1, color=INK2, lw=1, ls=(0, (3, 2)))
    ax.set_xlabel('held-out: largest W / its 95% null value over the 6 tests  (< 1: no rejection)')
    ax.set_ylabel('held-out CRPS / CRPS of the true model\n(mean of y1, y2)')
    ax.legend(loc='upper left', bbox_to_anchor=(1.0, 1.0), fontsize=8)
    ax.set_title('Final simulators on held-out days 16–30 (point size and ×n: number of agents)', fontsize=9.5)
    save(fig, 'F8_heldout_certification' + SUFFIX)


def f11():
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 2.6), sharey=True, gridspec_kw={'wspace': 0.12})
    for ax, key, xl in ((axes[0], 'cost_usd', 'API cost until the loop ends (USD)'),
                        (axes[1], 'seconds', 'agent working time until the loop ends (minutes)')):
        for i, (arm, col, lab) in enumerate(ARMS):
            vals = [sum(round_cost(r, key) for r in run['rounds']) for run in agent_runs(arm)]
            if key == 'seconds':
                vals = [v / 60 for v in vals]
            ax.scatter(vals, [i] * len(vals), s=46, color=col, ec='white', lw=1.5, zorder=3)
            if vals:
                m = np.median(vals)
                ax.plot([m] * 2, [i - 0.25, i + 0.25], color=INK, lw=1.5)
                ax.text(m, i + 0.32, f'median {m:.2f}', ha='center', fontsize=7.5, color=INK)
        ax.set_yticks([0, 1])
        ax.set_yticklabels([lab for _, _, lab in ARMS])
        ax.set_ylim(-0.6, 1.7)
        ax.set_xlabel(xl)
        ax.set_xlim(left=0)
    axes[0].set_title(('Cost per pipeline, collector + builder' if SUFFIX else 'Cost per agent') + ' (dots; bar: median)', fontsize=9.5)
    save(fig, 'F11_cost' + SUFFIX)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if '--collector' in sys.argv:
        sys.argv.remove('--collector')
        use_collector_design()
    which = sys.argv[1:] or ['f1', 'f3', 'f4', 'f2', 'f5', 'f6', 'f9', 'f10', 'f7', 'f8', 'f11']
    for w in which:
        if w in ('f1', 'f3', 'f4'):
            getattr(mf, w)()
        else:
            globals()[w]()
