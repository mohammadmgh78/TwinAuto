"""Held-out subtrace-conditional validation of the agent-built P03 simulators (days 16-30).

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
    ('Reference (true rule)', RES / 'P03_reference' / 'heldout.json'),
    ('Correct + feedback', RES / 'P03_correct_feedback_run1' / 'final_eval.json'),
    ('Correct, no feedback', RES / 'P03_correct_nofeedback_run1' / 'final_eval.json'),
    ('Vague + feedback ✗', RES / 'P03_vague_feedback_run1' / 'final_eval.json'),
    ('Vague, no feedback', RES / 'P03_vague_nofeedback_run1' / 'final_eval.json'),
    ('Incorrect + feedback', RES / 'P03_incorrect_feedback_run1' / 'final_eval.json'),
    ('Incorrect, no feedback ✗', RES / 'P03_incorrect_nofeedback_run1' / 'final_eval.json'),
]
FACTORS = ['Arrivals P', 'Arrivals S', 'Service', 'Logic']
FACTOR_COLORS = [BLUE, ORANGE, YELLOW, AQUA]


def load(path):
    d = json.loads(path.read_text())
    return d.get('heldout', d)


DATA = [(label, load(p)) for label, p in SIMS]
BITS = [tuple(r['bits']) for r in DATA[0][1]['rows'] if r['output'] == 'y1']
CODE = [''.join('H' if b else 'S' for b in bits) for bits in BITS]


def w_matrix(out):
    return np.array([[next(r['W1'] for r in d['rows'] if tuple(r['bits']) == b and r['output'] == out)
                      for b in BITS] for _, d in DATA])


def fig_w():
    cmap = LinearSegmentedColormap.from_list('seq', SEQ)
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.5))
    for ax, out in zip(axes, ['y1', 'y2']):
        M = w_matrix(out)
        ax.imshow(M, cmap=cmap, vmin=0, vmax=0.12, aspect='auto')
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                v = M[i, j]
                ax.text(j, i, f'{v:.3f}', ha='center', va='center', fontsize=7,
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
             f'Bold: above {NULL_Q95}, the correct-model 95th percentile. ✗ = agent built a wrong mechanism.',
             color=INK2, fontsize=7)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    fig.savefig(FIG / 'figP3A_heldout_w.png', dpi=200)
    plt.close(fig)


def fig_importance():
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.3), sharey=True)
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
    fig.savefig(FIG / 'figP3B_heldout_importance.png', dpi=200)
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
    (FIG / 'tableP3_heldout.md').write_text('\n'.join(lines), encoding='utf8')


if __name__ == '__main__':
    fig_w()
    fig_importance()
    table()
    print('saved')
