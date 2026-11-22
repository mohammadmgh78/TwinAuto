"""Held-out subtrace-conditional validation of the agent-built P03b simulators (days 16-30), 5 seeds.

Fig. P3-A: W1 for every simulator x configuration (y1 and y2 panels).
Fig. P3-B: tree-based importance per simulator (y1 and y2 panels), largest W1 printed beside.
Reads results/agent_runs/<folder>/final_eval.json (agents) and P03_reference/heldout.json.

Usage (from the TwinAuto folder): python -I reports/make_figures_p03.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / 'results' / 'agent_runs'
FIG = ROOT / 'reports' / 'figures'
FIG.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, AQUA, YELLOW = '#2a78d6', '#eb6834', '#1baf7a', '#eda100'
INK, INK2, GRID, SURFACE = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
SEQ = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95', '#0d366b']
plt.rcParams.update({
    'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
    'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
    'axes.titlesize': 9.5, 'axes.titleweight': 'bold', 'legend.frameon': False,
})
NULL_Q95 = 0.0374

SIMS = [  # (label, file)
    ('Reference (true rule)', RES / 'P03b_reference' / 'final_eval.json'),
    ('Correct + feedback', RES / 'P03b_correct_feedback_run1' / 'final_eval.json'),
    ('Correct, no feedback', RES / 'P03b_correct_nofeedback_run1' / 'final_eval.json'),
    ('Incorrect + feedback', RES / 'P03b_incorrect_feedback_run1' / 'final_eval.json'),
    ('Incorrect, no feedback', RES / 'P03b_incorrect_nofeedback_run1' / 'final_eval.json'),
    ('Incorrect + feedback, strict', RES / 'P03b_incorrect_feedback_strict1' / 'final_eval.json'),
    ('Incorrect, no feedback, strict', RES / 'P03b_incorrect_nofeedback_strict1' / 'final_eval.json'),
    ('Incorrect + feedback, adaptive', RES / 'P03b_incorrect_feedback_adapt1' / 'final_eval.json'),
]
FACTORS = ['Arrivals P', 'Arrivals S', 'Service', 'Logic']
FACTOR_COLORS = [BLUE, ORANGE, YELLOW, AQUA]


def load(path):
    d = json.loads(path.read_text())
    return d.get('heldout', d)


DATA = [(label, load(p)) for label, p in SIMS]
BITS = [tuple(r['bits']) for r in DATA[0][1]['rows'] if r['output'] == 'y1']
CODE = [''.join('H' if b else 'S' for b in bits) for bits in BITS]


def w_matrix(out, key='W1'):
    return np.array([[next(r.get(key, r['W1']) for r in d['rows'] if tuple(r['bits']) == b and r['output'] == out)
                      for b in BITS] for _, d in DATA])


def fig_w():
    cmap = LinearSegmentedColormap.from_list('seq', SEQ)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.6))
    for ax, out in zip(axes, ['y1', 'y2']):
        M, MN, MX = w_matrix(out), w_matrix(out, 'W1_min'), w_matrix(out, 'W1_max')
        ax.imshow(np.minimum(M, 0.12), cmap=cmap, vmin=0, vmax=0.12, aspect='auto')
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                v = M[i, j]
                ax.text(j, i, f'{v:.3f}\n[{MN[i, j]:.3f}–{MX[i, j]:.3f}]', ha='center', va='center', fontsize=5.6,
                        color=SURFACE if v > 0.07 else INK, fontweight='bold' if v > NULL_Q95 else 'normal')
        ax.set_xticks(range(len(CODE)), CODE, fontsize=7.5, family='monospace')
        ax.set_yticks(range(len(DATA)), [l for l, _ in DATA] if out == 'y1' else [''] * len(DATA))
        ax.set_title('y1: Premium mean wait' if out == 'y1' else 'y2: Standard mean wait', loc='left')
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.text(0.01, 0.015,
             'Configuration code: Premium arrivals, Standard arrivals, service (H = historical, S = simulated); '
             'HHH = full replay.\n'
             f'Bold: above {NULL_Q95}, the correct-model 95th percentile. Values: mean over 5 seeds, with [min–max].',
             color=INK2, fontsize=7)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIG / 'figP3bA_heldout_w.png', dpi=200)
    plt.close(fig)


def fig_importance():
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.7), sharey=True)
    rows = list(range(len(DATA)))[::-1]
    for ax, out in zip(axes, ['y1', 'y2']):
        left = np.zeros(len(DATA))
        for f, c in zip(FACTORS, FACTOR_COLORS):
            v = np.array([DATA[i][1]['importance'][out][f] for i in rows])
            ax.barh(range(len(DATA)), v, left=left, color=c, height=0.62, edgecolor=SURFACE, linewidth=2, label=f)
            left += v
        for k, i in enumerate(rows):
            wmax = max(r['W1'] for r in DATA[i][1]['rows'] if r['output'] == out)
            ax.text(1.02, k, f'max W₁ {wmax:.3f}', va='center', fontsize=7, color=INK2)
        ax.set_xlim(0, 1)
        ax.set_yticks(range(len(DATA)), [DATA[i][0] for i in rows])
        ax.set_xlabel('Share of importance')
        ax.set_title('y1: Premium mean wait' if out == 'y1' else 'y2: Standard mean wait', loc='left')
        ax.tick_params(axis='y', length=0)
        ax.spines['left'].set_visible(False)
    axes[0].legend(ncol=4, loc='lower left', bbox_to_anchor=(0, 1.1), fontsize=7.5)
    fig.tight_layout()
    fig.subplots_adjust(wspace=0.5)
    fig.savefig(FIG / 'figP3bB_heldout_importance.png', dpi=200)
    plt.close(fig)


def fig_rounds():
    """Adaptive agent, repair days 1-15: W1 per configuration in round 1 vs round 2, and importance."""
    d = RES / 'P03b_incorrect_feedback_adapt1'
    rounds = [json.loads((d / f'round{k}.json').read_text()) for k in (1, 2)]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.6), gridspec_kw={'width_ratios': [1, 1, 0.8]})
    x = np.arange(len(BITS))
    for ax, out in zip(axes[:2], ['y1', 'y2']):
        for k, (res, c) in enumerate(zip(rounds, [ORANGE, BLUE])):
            rows = [next(r for r in res['rows'] if tuple(r['bits']) == b and r['output'] == out) for b in BITS]
            w = np.array([r['W1'] for r in rows])
            err = np.array([[r['W1'] - r['W1_min'] for r in rows], [r['W1_max'] - r['W1'] for r in rows]])
            ax.bar(x + (k - 0.5) * 0.38, w, 0.36, yerr=err, color=c, edgecolor=SURFACE, linewidth=1,
                   error_kw={'ecolor': INK2, 'lw': 0.8, 'capsize': 2},
                   label=['Round 1: as described (cutoff 3 min)', 'Round 2: after feedback'][k])
            for xi, r in zip(x, rows):
                if r['p_holm'] < 0.05:
                    ax.text(xi + (k - 0.5) * 0.38, r['W1_max'] + 0.004, 'rej.', ha='center', fontsize=6.5, color=INK)
        ax.axhline(NULL_Q95, color=INK2, lw=0.8, ls='--')
        ax.set_xticks(x, CODE, fontsize=7.5, family='monospace')
        ax.set_ylim(0, 0.17)
        ax.set_ylabel('W₁ (mean of 3 seeds, min–max bar)')
        ax.set_title('y1: Premium mean wait' if out == 'y1' else 'y2: Standard mean wait', loc='left')
        ax.grid(axis='y', color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].legend(fontsize=7.5, loc='upper left')
    ax = axes[2]
    labels, left = [], None
    ylab = ['R1 y1', 'R1 y2', 'R2 y1', 'R2 y2'][::-1]
    vals = [(rounds[k]['importance'][o]) for k in (1, 0) for o in ('y2', 'y1')]
    left = np.zeros(4)
    for f, c in zip(FACTORS, FACTOR_COLORS):
        v = np.array([d_[f] for d_ in vals])
        ax.barh(range(4), v, left=left, color=c, height=0.6, edgecolor=SURFACE, linewidth=2, label=f)
        left += v
    ax.set_yticks(range(4), ylab)
    ax.set_xlim(0, 1)
    ax.set_xlabel('Share of importance')
    ax.set_title('Importance by round', loc='left')
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0)
    ax.legend(ncol=2, fontsize=7, loc='lower left', bbox_to_anchor=(0, 1.08))
    fig.text(0.01, 0.01, "Days 1-15 (the agent's data). "
             ' Configuration code as in Fig. P3b-A. '
             f'Dashed line: {NULL_Q95}. "rej." = Holm p < 0.05.', color=INK2, fontsize=7)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(FIG / 'figP3bC_adaptive_rounds.png', dpi=200)
    plt.close(fig)


def table():
    lines = ['| Simulator | Output | ' + ' | '.join(CODE) + ' | ' + ' | '.join(FACTORS) + ' |',
             '|' + '---|' * (2 + len(CODE) + len(FACTORS))]
    for label, d in DATA:
        for out in ('y1', 'y2'):
            ws = [next(r['W1'] for r in d['rows'] if tuple(r['bits']) == b and r['output'] == out) for b in BITS]
            imp = [d['importance'][out][f] for f in FACTORS]
            lines.append(f'| {label} | {out} | ' + ' | '.join(f'{w:.3f}' for w in ws) + ' | '
                         + ' | '.join(f'{v:.2f}' for v in imp) + ' |')
    (FIG / 'tableP3b_heldout.md').write_text('\n'.join(lines), encoding='utf8')


if __name__ == '__main__':
    fig_w()
    fig_importance()
    fig_rounds()
    table()
    print('saved')
