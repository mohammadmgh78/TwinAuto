"""Joint bivariate test figures for P03b or P03c (engine/joint.py). Full replay is not tested.

Fig. P3c-A: held-out W2 per simulator x configuration, shown as W2 / (null 95th percentile),
            so 1 = rejection threshold of a single test; cell text gives W2 [min-max] and Holm p.
Fig. P3c-B: held-out importance per simulator.
Fig. P3c-C: adaptive agent, days 1-15: W2 per configuration in round 1 vs round 2 (with the null
            95th percentile marked), and importance by round.

Usage (from the TwinAuto folder): python -I reports/make_figures_joint.py --problem P03c
"""
import argparse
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
SIMS_BY_PROBLEM = {
    'P03b': [
        ('Reference (true rule)', 'P03b_reference'),
        ('Correct + feedback', 'P03b_correct_feedback_run1'),
        ('Correct, no feedback', 'P03b_correct_nofeedback_run1'),
        ('Incorrect + feedback (run1)', 'P03b_incorrect_feedback_run1'),
        ('Incorrect, no feedback (run1)', 'P03b_incorrect_nofeedback_run1'),
        ('Incorrect + feedback, strict', 'P03b_incorrect_feedback_strict1'),
        ('Incorrect, no feedback, strict', 'P03b_incorrect_nofeedback_strict1'),
        ('Incorrect + feedback, repairs', 'P03b_incorrect_feedback_adapt1'),
    ],
    'P04': [
        ('Reference (true mechanisms)', 'P04_reference'),
        ('Incorrect + feedback, rep 1', 'P04_incorrect_feedback_rep1'),
        ('Incorrect + feedback, rep 2', 'P04_incorrect_feedback_rep2'),
        ('Incorrect + feedback, rep 3', 'P04_incorrect_feedback_rep3'),
        ('Incorrect, no feedback, rep 1', 'P04_incorrect_nofeedback_rep1'),
        ('Incorrect, no feedback, rep 2', 'P04_incorrect_nofeedback_rep2'),
        ('Incorrect, no feedback, rep 3', 'P04_incorrect_nofeedback_rep3'),
    ],
    'P05': [('Reference (true mechanisms)', 'P05_reference')] + [
        (f'Incorrect + feedback, rep {k}', f'P05_incorrect_feedback_rep{k}') for k in (1, 2, 3)] + [
        (f'Incorrect, no feedback, rep {k}', f'P05_incorrect_nofeedback_rep{k}') for k in (1, 2, 3)],
    'P03c': [
        ('Reference (true rule)', 'P03c_reference'),
        ('Incorrect, no feedback' + chr(10) + '(implements "3 min")', 'P03c_incorrect_nofeedback_strict1'),
        ('Incorrect + feedback' + chr(10) + '(repairs until pass)', 'P03c_incorrect_feedback_adapt1'),
    ],
}
ap = argparse.ArgumentParser()
ap.add_argument('--problem', default='P03c', choices=list(SIMS_BY_PROBLEM))
PROB = ap.parse_args().problem
SIMS = [(l, RES / f / 'final_eval.json') for l, f in SIMS_BY_PROBLEM[PROB]]
TAG = PROB[1:]  # e.g. 03c -> figP3cA..., 04 -> figP4A...
FACTORS = ['Arrivals P', 'Arrivals S', 'Service', 'Logic']
FACTOR_COLORS = [BLUE, ORANGE, YELLOW, AQUA]
DATA = [(l, json.loads(p.read_text())['heldout']) for l, p in SIMS]
BITS = [tuple(r['bits']) for r in DATA[0][1]['rows']]
CODE = [''.join('H' if b else 'S' for b in bits) for bits in BITS]


def row(d, b):
    return next(r for r in d['rows'] if tuple(r['bits']) == b)


def fig_w():
    cmap = LinearSegmentedColormap.from_list('seq', SEQ)
    fig, ax = plt.subplots(figsize=(10, 1.2 + 0.75 * len(DATA)))
    M = np.array([[row(d, b)['W2'] / row(d, b)['null_q95'] for b in BITS] for _, d in DATA])
    ax.imshow(M, cmap=cmap, vmin=0.5, vmax=2.5, aspect='auto')
    for i, (_, d) in enumerate(DATA):
        for j, b in enumerate(BITS):
            r = row(d, b)
            rej = r['p_holm'] < 0.05
            ax.text(j, i, f"{r['W2']:.3f}\n[{r['W2_min']:.3f}–{r['W2_max']:.3f}]\np={r['p_holm']:.3f}",
                    ha='center', va='center', fontsize=6.4, color=SURFACE if M[i, j] > 1.6 else INK,
                    fontweight='bold' if rej else 'normal')
    ax.set_xticks(range(len(CODE)), CODE, fontsize=8, family='monospace')
    ax.set_yticks(range(len(DATA)), [l for l, _ in DATA])
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title('Held-out joint test of (y1, y2): W₂ per configuration (colour = W₂ / 95% null quantile)',
                 loc='left')
    fig.text(0.01, 0.015, 'Configuration code: Premium arrivals, Standard arrivals, service (H = historical, '
             'S = simulated); full replay (HHH) is not tested.' + chr(10) + 'Values: mean W₂ over 5 seeds [min–max], Holm p (mean). '
             'Bold: rejected (Holm p < 0.05).', color=INK2, fontsize=7)
    fig.tight_layout(rect=(0, 0.6 / (1.2 + 0.75 * len(DATA)), 1, 1))
    fig.savefig(FIG / f'figP{TAG[1:]}A_heldout_w2.png', dpi=200)
    plt.close(fig)


def fig_importance():
    fig, ax = plt.subplots(figsize=(7.8, 1.0 + 0.5 * len(DATA)))
    rows = list(range(len(DATA)))[::-1]
    left = np.zeros(len(DATA))
    for f, c in zip(FACTORS, FACTOR_COLORS):
        v = np.array([DATA[i][1]['importance'][f] for i in rows])
        ax.barh(range(len(DATA)), v, left=left, color=c, height=0.6, edgecolor=SURFACE, linewidth=2, label=f)
        left += v
    for k, i in enumerate(rows):
        n_rej = sum(r['p_holm'] < 0.05 for r in DATA[i][1]['rows'])
        ax.text(1.02, k, f'{n_rej}/{len(DATA[i][1]["rows"])} rejected', va='center', fontsize=7.5, color=INK2)
    ax.set_xlim(0, 1)
    ax.set_yticks(range(len(DATA)), [DATA[i][0].replace('\n', ' ') for i in rows])
    ax.set_xlabel('Share of importance (joint W₂)')
    ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    ax.legend(ncol=4, loc='lower left', bbox_to_anchor=(0, 1.02), fontsize=7.5)
    fig.tight_layout()
    fig.savefig(FIG / f'figP{TAG[1:]}B_heldout_importance.png', dpi=200)
    plt.close(fig)


def fig_rounds():
    d = RES / f'{PROB}_incorrect_feedback_adapt1'
    rounds = [json.loads((d / f'round{k}.json').read_text()) for k in (1, 2)]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.4), gridspec_kw={'width_ratios': [2.2, 1]})
    ax = axes[0]
    x = np.arange(len(BITS))
    for k, (res, c) in enumerate(zip(rounds, [ORANGE, BLUE])):
        rs = [row(res, b) for b in BITS]
        w = np.array([r['W2'] for r in rs])
        err = np.array([[r['W2'] - r['W2_min'] for r in rs], [r['W2_max'] - r['W2'] for r in rs]])
        ax.bar(x + (k - 0.5) * 0.38, w, 0.36, yerr=err, color=c, edgecolor=SURFACE, linewidth=1,
               error_kw={'ecolor': INK2, 'lw': 0.8, 'capsize': 2},
               label=['Round 1: as described (cutoff 3 min)', 'Round 2: after feedback'][k])
        for xi, r in zip(x, rs):
            ax.plot([xi + (k - 0.5) * 0.38 - 0.18, xi + (k - 0.5) * 0.38 + 0.18], [r['null_q95']] * 2,
                    color=INK, lw=1.2)
            if r['p_holm'] < 0.05:
                ax.text(xi + (k - 0.5) * 0.38, r['W2_max'] + 0.01, 'rej.', ha='center', fontsize=6.5, color=INK)
    ax.set_xticks(x, CODE, fontsize=8, family='monospace')
    ax.set_ylabel('Joint W₂ (mean of 3 seeds)')
    ax.set_title('Adaptive agent on days 1–15 (black tick: 95% null quantile)', loc='left')
    ax.grid(axis='y', color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(fontsize=7.5, loc='upper left')
    ax = axes[1]
    left = np.zeros(2)
    for f, c in zip(FACTORS, FACTOR_COLORS):
        v = np.array([rounds[1]['importance'][f], rounds[0]['importance'][f]])
        ax.barh([0, 1], v, left=left, color=c, height=0.55, edgecolor=SURFACE, linewidth=2, label=f)
        left += v
    ax.set_yticks([0, 1], ['Round 2', 'Round 1'])
    ax.set_xlim(0, 1)
    ax.set_xlabel('Share of importance')
    ax.set_title('Importance by round', loc='left')
    ax.spines['left'].set_visible(False)
    ax.tick_params(axis='y', length=0)
    ax.legend(ncol=2, fontsize=7, loc='lower left', bbox_to_anchor=(0, 1.1))
    fig.tight_layout()
    fig.savefig(FIG / f'figP{TAG[1:]}C_adaptive_rounds.png', dpi=200)
    plt.close(fig)


if __name__ == '__main__':
    fig_w()
    fig_importance()
    if (RES / f'{PROB}_incorrect_feedback_adapt1' / 'round1.json').exists():
        fig_rounds()
    print('saved')
