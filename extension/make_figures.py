"""Figures for extension/methodology.md.

Real data:   F1 (diagram), F3 (computed example), F4 (harness step replay on P01, threshold 5),
             F9 (toy computation of the per-decision PIT test).
Mock-ups:    F2, F5, F6, F7, F8, F10, F11 show the planned layout with made-up numbers and carry an
             "ILLUSTRATIVE" watermark. They are replaced once the experiments exist.

Run from the TwinAuto folder:  python -I extension/make_figures.py
"""
import importlib.util
import pickle
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'extension' / 'figures'
OUT.mkdir(exist_ok=True)

# palette (reference instance, light mode)
INK, INK2, MUTED, GRID = '#0b0b0b', '#52514e', '#8a8984', '#e4e3df'
mf_YELLOW = '#c98500'
BLUE, ORANGE, AQUA, YELLOW, VIOLET, RED = '#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#6250d6', '#e34948'
REAL = '#7d7c77'   # the real system, neutral

plt.rcParams.update({
    'font.size': 9, 'axes.edgecolor': MUTED, 'axes.labelcolor': INK2, 'xtick.color': INK2,
    'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': False,
    'figure.facecolor': 'white', 'axes.facecolor': 'white', 'legend.frameon': False,
    'axes.titlesize': 10, 'axes.titleweight': 'bold', 'axes.titlecolor': INK, 'axes.titlelocation': 'left'})


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def watermark(fig):
    fig.text(0.5, 0.5, 'ILLUSTRATIVE — made-up numbers', ha='center', va='center', rotation=20,
             fontsize=26, color=RED, alpha=0.18, weight='bold')


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=170, bbox_inches='tight')
    plt.close(fig)
    print('wrote', OUT / f'{name}.png')


# ---------------------------------------------------------------- F1 pipeline

def f1():
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 40)
    ax.axis('off')

    def box(x, y, w, h, title, body, color):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.4,rounding_size=1.2',
                                    fc='white', ec=color, lw=1.6))
        ax.text(x + w / 2, y + h - 2.2, title, ha='center', va='top', fontsize=8.8, weight='bold', color=INK,
                linespacing=1.2)
        ax.text(x + w / 2, y + h - 9.6, body, ha='center', va='top', fontsize=7.6, color=INK2, linespacing=1.35)

    def arrow(x0, y0, x1, y1, text='', color=INK2, rad=0.0, ty=0.0):
        ax.annotate('', xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle='-|>', color=color, lw=1.3, connectionstyle=f'arc3,rad={rad}'))
        if text:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + ty, text, ha='center', va='center', fontsize=7.5, color=color)

    fig.set_size_inches(12.5, 4.4)
    ax.set_xlim(-2, 124)
    ax.set_ylim(-5, 56)
    box(0, 21, 16, 20, 'Decision maker\n& real system', 'documents, answers;\nhistory: states, traces,\nevent log, outputs', REAL)
    box(20, 21, 17, 20, 'Collector agent', 'asks the decision maker,\nreads documents and\nreports; writes the\nsystem description', mf_YELLOW)
    box(41, 21, 16, 20, 'Builder agent', 'implements the\ndescription; fits the\ninput models', ORANGE)
    box(61, 21, 19, 20, 'Simulator M', 'logic L (deterministic)\ninput models F̂ (stochastic)\nhot start, fixed inputs,\nrecording', BLUE)
    box(85, 26, 18, 16, 'Stage 1\nstep replay', 'deterministic test of\nthe logic, per component', VIOLET)
    box(85, 2, 18, 16, 'Stage 2\nsubtrace-conditional', 'stochastic test of\nthe input models', AQUA)
    box(107, 14, 16, 16, 'Stage 3\nheld-out', 'logic + inputs\non unseen days', INK2)
    arrow(16.6, 31, 19.4, 31)
    arrow(37.6, 31, 40.4, 31)
    arrow(57.6, 31, 60.4, 31)
    arrow(80.6, 33, 84.4, 33)
    arrow(94, 25.4, 94, 18.6, '', VIOLET)
    ax.text(95, 22, 'no mismatches', fontsize=7.5, color=VIOLET, va='center')
    arrow(103.6, 10, 106.4, 16, '', AQUA)
    ax.text(105.5, 6.5, 'no\nrejections', fontsize=7.5, color=AQUA, va='center')
    arrow(90, 42.6, 28.5, 40.6, '', VIOLET, rad=0.22)
    ax.text(59, 53.5, 'test report to the collector: which component, in which states, examples', ha='center',
            fontsize=7.8, color=VIOLET)
    arrow(84.4, 8, 28.5, 21.4, '', AQUA, rad=-0.3)
    ax.text(50, -3.5, 'test report to the collector: W, p-values, which input model', ha='center', fontsize=7.8,
            color=AQUA)
    save(fig, 'F1_pipeline')


# ---------------------------------------------------------------- F3 step replay on one period

def unsub(s):
    return int(s.translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789')))


def intervals(steps, service, init):
    """Service intervals per server from a list of steps (t, ev, decisions, before)."""
    bars = {0: [], 1: []}
    for j, (cid, end) in enumerate(init):
        bars[j].append((0.0, end, cid))
    arrivals = []
    for t, ev, dec, _ in steps:
        for comp, d in dec:
            if d.startswith('S1 starts') or d.startswith('S2 starts'):
                j = int(d[1]) - 1
                cid = unsub(d.split('C')[-1])
                bars[j].append((t, t + service[cid - 1], cid))
            if comp == 'L1':
                arrivals.append((t, d))
    return bars, arrivals


def f3():
    ex = load('tre', ROOT / 'extension' / 'token_replay_example.py')
    arrivals, service = ex.make_traces(15, 10.0, n_initial=4)
    service[0], service[1] = 1.10, 0.80
    start = {'time': 0.0, 'queue': [3, 4], 'servers': [(1, 1.10), (2, 0.80)]}
    real, _ = ex.run(start, arrivals, service, ex.REAL_THRESHOLD, 10.0)
    model, _ = ex.run(start, arrivals, service, ex.MODEL_THRESHOLD, 10.0)
    init = [(1, 1.10), (2, 0.80)]
    rb, ra = intervals(real, service, init)
    mb, ma = intervals(model, service, init)

    fig, axes = plt.subplots(2, 1, figsize=(10, 5.4), sharex=True, gridspec_kw={'hspace': 0.55})
    ylab = {2: 'Arrivals', 1: 'Server 1', 0: 'Server 2'}

    def tracks(ax):
        ax.set_yticks([0, 1, 2])
        ax.set_yticklabels([ylab[0], ylab[1], ylab[2]])
        ax.set_ylim(-0.6, 2.6)
        ax.spines['left'].set_visible(False)
        ax.tick_params(axis='y', length=0)
        for y in (0.5, 1.5):
            ax.axhline(y, color=GRID, lw=0.8)

    def draw(ax, bars, arrs, y_off, h, color, label=True):
        for j, row in ((0, 1), (1, 0)):
            for s, e, cid in bars[j]:
                e = min(e, 10.0)
                ax.add_patch(Rectangle((s, row + y_off - h / 2), e - s, h, fc=color, ec='white', lw=1.0))
                if label and e - s > 0.45:
                    ax.text((s + e) / 2, row + y_off, f'C{cid}', ha='center', va='center', fontsize=7,
                            color='white', weight='bold')
        for t, d in arrs:
            if d == 'admit':
                ax.plot([t], [2 + y_off], marker='|', ms=9, mew=1.6, color=color)
            else:
                ax.plot([t], [2 + y_off], marker='x', ms=7, mew=1.6, color=color)

    # (a) step replay
    ax = axes[0]
    tracks(ax)
    for t, *_ in real:
        ax.axvline(t, color=GRID, lw=0.7, zorder=0)
    draw(ax, rb, ra, 0, 0.55, REAL)
    for t, w in ((3.75, 3), (9.04, 4)):
        ax.plot([t], [0.42], marker='v', ms=8, color=RED)
        ax.text(t - 0.08, -0.47, f'simulator: Server 2 stays idle ({w} waiting)',
                fontsize=7.5, color=RED, va='center', ha='right')
    ax.set_title('(a) Step replay: the simulator is hot-started before every real event (grey lines)')
    ax.text(10.1, 2, '| admit\n× balk', fontsize=7, color=INK2, va='center')

    # (b) free run
    ax = axes[1]
    tracks(ax)
    draw(ax, rb, ra, 0.17, 0.3, REAL, label=False)
    draw(ax, mb, ma, -0.17, 0.3, BLUE, label=False)
    ax.axvline(3.75, color=RED, lw=1.0, ls='--')
    ax.text(3.8, 2.4, 'faulty decision (3.75)', color=RED, fontsize=7.5, va='center')
    ax.set_ylim(-1.1, 2.7)
    ax.text(3.85, -0.85, 'from here on the runs never re-align: service intervals, '
                         'server assignments and balks differ', fontsize=7.5, color=INK2, va='center')
    ax.annotate('balks differ: comparing logs would\nwrongly blame admission (L1)', xy=(6.38, 1.83),
                xytext=(7.4, 2.35), fontsize=7.5, color=INK2, va='center',
                arrowprops=dict(arrowstyle='-', color=MUTED, lw=0.8))
    ax.set_title('(b) Free run: no hot starts, one wrong decision changes everything after it')
    ax.plot([], [], color=REAL, lw=6, label='real system')
    ax.plot([], [], color=BLUE, lw=6, label='simulator (threshold 5)')
    ax.legend(loc='upper left', bbox_to_anchor=(0, -0.22), ncol=2, fontsize=8)
    ax.set_xlabel('minutes from the start of the stretch')
    ax.set_xlim(0, 10)
    save(fig, 'F3_step_replay_example')


# ---------------------------------------------------------------- F4 where the rule is wrong (harness)

def harness_replay():
    tr = load('tr', ROOT / 'experiments' / 'method_p01_full' / 'token_replay.py')
    sim = load('h5', ROOT / 'experiments' / 'method_p01_full' / 'harness' / 'threshold5' / 'sim' / 'simulator.py')
    with open(ROOT / 'runs' / 'P01_full' / 'test' / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    summ, _ = tr.replay(sim.simulate_period, data['repair'])
    return summ


def f4():
    summ = harness_replay()
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.2), gridspec_kw={'wspace': 0.35})
    spec = [('L1', 'L1 admission', 'customers in system', 'P(admit)'),
            ('L3', 'L3 Server 1', 'customers waiting (Server 1 idle)', 'P(start)'),
            ('L4', 'L4 Server 2', 'customers waiting (Server 2 idle)', 'P(start)')]
    for ax, (c, title, xl, yl) in zip(axes, spec):
        rows = summ['where'][c]
        x = np.array([int(k) for k in rows])
        n = np.array([v[0] for v in rows.values()], float)
        r = np.array([v[1] for v in rows.values()]) / n
        m = np.array([v[2] for v in rows.values()]) / n
        mm = np.array([v[3] for v in rows.values()])
        ax.step(x, r, where='mid', color=REAL, lw=2, label='real system')
        ax.step(x, m, where='mid', color=BLUE, lw=2, ls=(0, (4, 2)), label='simulator')
        for xi, k in zip(x, mm):
            if k:
                ax.axvspan(xi - 0.5, xi + 0.5, color=RED, alpha=0.12, lw=0)
                ax.text(xi, 0.5, f'{k}', ha='center', va='center', fontsize=8, color=RED, weight='bold')
        ax.set_ylim(-0.08, 1.12)
        ax.set_xticks(x)
        ax.set_xlabel(xl)
        ax.set_ylabel(yl)
        ax.set_title(title + ('  (red: mismatches)' if c == 'L4' else ''), fontsize=9.5)
        ax.yaxis.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].legend(loc='lower left', fontsize=8)
    fig.suptitle('Decision rates by state, P01 days 1–15 (9,052 steps), simulator with Server 2 threshold 5',
                 x=0.06, ha='left', fontsize=10, weight='bold', y=1.04)
    save(fig, 'F4_where_rule_is_wrong')


# ---------------------------------------------------------------- mock-ups

def f2():
    rng = np.random.default_rng(1)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), gridspec_kw={'wspace': 0.3})
    u = rng.uniform(size=240)
    ax = axes[0]
    ax.hist(u, bins=10, range=(0, 1), color=BLUE, ec='white', lw=2)
    ax.axhline(24, color=INK2, lw=1, ls=(0, (3, 2)))
    ax.text(1.0, 25.5, 'uniform', ha='right', fontsize=8, color=INK2)
    ax.set_xlabel('PIT of the observed output (all inputs simulated)')
    ax.set_ylabel('periods')
    ax.set_title('(a) Output-level test: passes (W = 0.03, p = 0.61)')
    ax = axes[1]
    comps = ['L1 admission', 'L2 discipline', 'L3 Server 1', 'L4 Server 2', 'timing', 'bookkeeping']
    vals = [0, 0, 0, 640, 0, 0]
    ax.barh(comps[::-1], vals[::-1], color=[RED if v else GRID for v in vals[::-1]], height=0.55)
    for i, v in enumerate(vals[::-1]):
        ax.text(v + 10, i, str(v), va='center', fontsize=8, color=INK)
    ax.set_xlabel('step-replay mismatches')
    ax.set_title('(b) Step replay: Server 2 is wrong')
    fig.suptitle('Same simulator: a logic fault (Server 2 threshold) compensated by shorter fitted service times',
                 x=0.06, ha='left', fontsize=10, weight='bold', y=1.04)
    watermark(fig)
    save(fig, 'F2_why_separate')


def f5():
    comps = ['L1 admission', 'L2 discipline', 'L3 Server 1', 'L4 Server 2', 'timing', 'bookkeeping']
    n = len(comps)
    rng = np.random.default_rng(3)
    a = np.eye(n) * 0.9 + rng.uniform(0, 0.04, (n, n))
    a = a / a.sum(1, keepdims=True)
    b = np.zeros((n, 3))
    b[:, 2] = 0.8
    b[:, 0] = 0.12
    b[:, 1] = 0.08
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), gridspec_kw={'width_ratios': [1.6, 1], 'wspace': 0.45})
    for ax, m, xl, title in ((axes[0], a, comps, '(a) Step replay: component blamed'),
                             (axes[1], b, ['Arrivals', 'Service', 'Logic'], '(b) Output-level attribution')):
        ax.imshow(m, cmap='Blues', vmin=0, vmax=1, aspect='auto')
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                ax.text(j, i, f'{m[i, j]:.2f}', ha='center', va='center', fontsize=7,
                        color='white' if m[i, j] > 0.55 else INK)
        ax.set_xticks(range(len(xl)))
        ax.set_xticklabels(xl, rotation=30, ha='right')
        ax.set_yticks(range(n))
        ax.set_yticklabels(comps)
        ax.set_title(title)
        ax.spines[:].set_visible(False)
    axes[0].set_ylabel('planted faulty component')
    watermark(fig)
    save(fig, 'F5_localization_accuracy')


def f6():
    fig, ax = plt.subplots(figsize=(7, 3.2))
    factors = ['Arrivals', 'Service', 'Logic']
    before = [0.06, 0.12, 0.82]
    after = [0.05, 0.92, 0.03]
    x = np.arange(3)
    ax.bar(x - 0.19, before, 0.36, color=ORANGE, label='before stage 1 (logic fault present)')
    ax.bar(x + 0.19, after, 0.36, color=BLUE, label='after stage 1 (logic verified)')
    for xi, v in zip(x - 0.19, before):
        ax.text(xi, v + 0.02, f'{v:.2f}', ha='center', fontsize=8, color=INK)
    for xi, v in zip(x + 0.19, after):
        ax.text(xi, v + 0.02, f'{v:.2f}', ha='center', fontsize=8, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels(factors)
    ax.set_ylabel('importance share')
    ax.set_ylim(0, 1.1)
    ax.legend(loc='upper left', fontsize=8)
    ax.set_title('Stage 2 attribution for a simulator whose service model is wrong')
    watermark(fig)
    save(fig, 'F6_attribution_after_stage1')


def f7():
    r = np.arange(0, 9)
    a = 1 - np.exp(-r / 1.2)
    b = 0.55 * (1 - np.exp(-r / 3.0))
    fig, ax = plt.subplots(figsize=(7, 3.4))
    for y, c, lab in ((b, ORANGE, 'output-level feedback only'), (a, BLUE, 'output-level + step replay')):
        ax.plot(r, y, color=c, lw=2, marker='o', ms=5, mec='white', mew=1.5)
        ax.fill_between(r, np.clip(y - 0.12, 0, 1), np.clip(y + 0.12, 0, 1), color=c, alpha=0.15, lw=0)
        ax.text(8.15, y[-1], lab, color=INK, fontsize=8, va='center')
    ax.set_xlabel('repair round')
    ax.set_ylabel('fraction of agents passing')
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0, 8)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_title('Agent repair curves (bands: 95% interval over agents)')
    watermark(fig)
    save(fig, 'F7_repair_curves')


def f8():
    rng = np.random.default_rng(5)
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for c, lab, mx, my in ((ORANGE, 'output-level feedback only', 1.5, 1.25), (BLUE, 'with step replay', 0.75, 1.03)):
        x = rng.lognormal(np.log(mx), 0.35, 12)
        y = rng.lognormal(np.log(my), 0.06, 12)
        ax.scatter(x, y, s=46, color=c, ec='white', lw=1.5, label=lab, zorder=3)
    ax.axvline(1, color=INK2, lw=1, ls=(0, (3, 2)))
    ax.axhline(1, color=INK2, lw=1, ls=(0, (3, 2)))
    ax.text(1.03, 0.885, 'W = its 95% null value', fontsize=7.5, color=INK2, va='bottom')
    ax.text(2.7, 1.005, 'CRPS of the true model', fontsize=7.5, color=INK2, ha='right', va='bottom')
    ax.set_ylim(0.87, 1.45)
    ax.set_xlabel('held-out W / its 95% null value  (< 1: passes)')
    ax.set_ylabel('held-out CRPS / CRPS of the true model')
    ax.legend(loc='upper left', bbox_to_anchor=(1.0, 1.0), fontsize=8)
    ax.set_title('Held-out certification of the final simulators')
    watermark(fig)
    save(fig, 'F8_heldout_certification')


def f9():
    """Toy computation (real numbers): random routing, real p = 0.3, simulator p = 0.3 or 0.5."""
    rng = np.random.default_rng(11)
    n, p_true = 1000, 0.3
    d = rng.random(n) < p_true                      # real decisions: True = route to server 2

    def pits(p_model):
        v = rng.random(n)
        # decision order: False (0) < True (1); P(D < d) + V * P(D = d)
        return np.where(d, (1 - p_model) + v * p_model, v * (1 - p_model))

    fig, axes = plt.subplots(1, 2, figsize=(9, 3), sharey=True, gridspec_kw={'wspace': 0.15})
    for ax, pm, c in ((axes[0], 0.3, BLUE), (axes[1], 0.5, RED)):
        u = pits(pm)
        w = np.mean(np.abs(np.sort(u) - (2 * np.arange(1, n + 1) - 1) / (2 * n)))
        ax.hist(u, bins=10, range=(0, 1), color=c, ec='white', lw=2)
        ax.axhline(n / 10, color=INK2, lw=1, ls=(0, (3, 2)))
        ax.set_title(f'simulator routes with p = {pm}:  W = {w:.3f}', fontsize=9.5)
        ax.set_xlabel('per-decision randomized PIT')
    axes[0].set_ylabel('decisions')
    fig.suptitle('Random decisions (toy): real routing probability 0.3, 1,000 decisions',
                 x=0.06, ha='left', fontsize=10, weight='bold', y=1.05)
    save(fig, 'F9_random_decisions')


def f10():
    frac = np.array([0, 0.1, 0.2, 0.3, 0.4, 0.5])
    acc = np.array([0.97, 0.93, 0.84, 0.70, 0.55, 0.42])
    base = np.full_like(frac, 0.35)
    fig, ax = plt.subplots(figsize=(6.6, 3.3))
    ax.plot(frac, acc, color=BLUE, lw=2, marker='o', ms=5, mec='white', mew=1.5)
    ax.plot(frac, base, color=ORANGE, lw=2, ls=(0, (4, 2)))
    ax.text(0.505, acc[-1] + 0.03, 'step replay', fontsize=8, va='bottom')
    ax.text(0.505, base[-1] - 0.03, 'output-level\nattribution', fontsize=8, va='top')
    ax.set_xlabel('fraction of state variables hidden from the log')
    ax.set_ylabel('top-1 localization accuracy')
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0, 0.5)
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_title('Observability ablation')
    watermark(fig)
    save(fig, 'F10_observability')


def f11():
    fig, axes = plt.subplots(1, 2, figsize=(10, 2.6), gridspec_kw={'wspace': 0.6})
    arms = ['output-level only', 'with step replay']
    for ax, vals, lab in ((axes[0], [410, 290], 'thousand tokens to a passing simulator'),
                          (axes[1], [52, 38], 'minutes to a passing simulator')):
        ax.barh(arms, vals, color=[ORANGE, BLUE], height=0.4)
        ax.set_xlim(0, max(vals) * 1.18)
        for i, v in enumerate(vals):
            ax.text(v * 1.02, i, str(v), va='center', fontsize=8)
        ax.set_xlabel(lab)
    axes[0].set_title('Cost per arm (median over agents)')
    watermark(fig)
    save(fig, 'F11_cost')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    which = sys.argv[1:] or ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8', 'f9', 'f10', 'f11']
    for w in which:
        globals()[w]()
