"""Figures for the running TwinAuto report (P01, E0). Static PNGs for the paper draft.

Usage (from the TwinAuto folder): python -I reports/make_figures.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / 'results' / 'E0'
FIG = ROOT / 'reports' / 'figures'
FIG.mkdir(parents=True, exist_ok=True)

# Reference palette (dataviz skill, light mode): categorical slots in fixed order
BLUE, ORANGE, AQUA = '#2a78d6', '#eb6834', '#1baf7a'
INK, INK2, GRID, SURFACE = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
SEQ = ['#cde2fb', '#9ec5f4', '#6da7ec', '#3987e5', '#256abf', '#184f95', '#0d366b']
plt.rcParams.update({
    'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
    'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
    'axes.titlesize': 9.5, 'axes.titleweight': 'bold', 'legend.frameon': False,
})

SIMS = {'none': 'Correct', 'R1_ignored': 'Overflow rule ignored', 'R1_wrong_2': 'Threshold 2 (not 3)',
        'capacity_10': 'Capacity 10 (not 8)', 'service_+10%': 'Service mean +10%'}
CONFIGS = {'00': 'All\nsimulated', '01': 'Service\nhistorical', '10': 'Arrivals\nhistorical', '11': 'Full\nreplay'}
NULL_Q95 = 0.0374  # 95th percentile of W1 under a correct model, T = 240

att = json.loads((RES / 'attribution.json').read_text())


def fig_pit():
    """Fig 1: what a failed test looks like."""
    picks = ['none', 'service_+10%', 'R1_ignored']
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.3), sharey=True)
    for ax, s in zip(axes, picks):
        u = np.array(att[s]['pit']['00_Y1'])
        w = next(r['W1'] for r in att[s]['table'] if r['config'] == '00' and r['output'] == 'Y1')
        ax.hist(u, bins=10, range=(0, 1), color=BLUE, edgecolor=SURFACE, linewidth=2)
        ax.axhline(len(u) / 10, color=INK2, ls='--', lw=1)
        ax.set_title(SIMS[s], loc='left')
        ax.text(0.03, 0.95, f'W₁ = {w:.3f}', transform=ax.transAxes, va='top', color=INK)
        ax.set_xlabel('PIT value of the real output')
        ax.yaxis.grid(True, color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel('Number of periods')
    axes[2].text(0.02, 27, 'expected if correct', color=INK2, fontsize=7.5, va='bottom')
    fig.tight_layout()
    fig.savefig(FIG / 'fig1_pit_histograms.png', dpi=200)
    plt.close(fig)


def fig_wtable():
    """Fig 2: W1 by simulator and configuration."""
    cmap = LinearSegmentedColormap.from_list('seq', SEQ)
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
    for ax, out in zip(axes, ['Y1', 'Y2']):
        M = np.array([[next(r['W1'] for r in att[s]['table'] if r['config'] == c and r['output'] == out)
                       for c in CONFIGS] for s in SIMS])
        ax.imshow(M, cmap=cmap, vmin=0, vmax=0.5, aspect='auto')
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                flag = M[i, j] > NULL_Q95
                ax.text(j, i, f'{M[i, j]:.3f}', ha='center', va='center', fontsize=8,
                        color=SURFACE if M[i, j] > 0.25 else INK, fontweight='bold' if flag else 'normal')
        ax.set_xticks(range(4), CONFIGS.values(), fontsize=8)
        ax.set_yticks(range(len(SIMS)), SIMS.values() if out == 'Y1' else [''] * len(SIMS))
        ax.set_title('Y1: mean time in system' if out == 'Y1' else 'Y2: Server 2 busy fraction', loc='left')
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.text(0.01, 0.01, f'Bold: above the 95th percentile of W₁ for a correct model ({NULL_Q95}).',
             color=INK2, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / 'fig2_w_table.png', dpi=200)
    plt.close(fig)


def fig_importance():
    """Fig 3: regression-tree importance, with the largest W1 as the absolute size."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.7), sharey=True)
    names, colors = ['Arrivals', 'Service', 'Logic'], [BLUE, ORANGE, AQUA]
    sims = list(SIMS)[::-1]
    for ax, out in zip(axes, ['Y1', 'Y2']):
        left = np.zeros(len(sims))
        for n, c in zip(names, colors):
            v = np.array([att[s]['attribution'][out]['tree']['importance'][n] for s in sims])
            ax.barh(range(len(sims)), v, left=left, color=c, height=0.62, edgecolor=SURFACE,
                    linewidth=2, label=n)
            left += v
        for i, s in enumerate(sims):
            wmax = max(r['W1'] for r in att[s]['table'] if r['output'] == out)
            ax.text(1.02, i, f'max W₁ {wmax:.3f}', va='center', fontsize=7.5, color=INK2)
        ax.set_xlim(0, 1)
        ax.set_yticks(range(len(sims)), [SIMS[s] for s in sims])
        ax.set_xlabel('Share of importance')
        ax.set_title('Y1: mean time in system' if out == 'Y1' else 'Y2: Server 2 busy fraction', loc='left')
        ax.tick_params(axis='y', length=0)
        ax.spines['left'].set_visible(False)
    axes[0].legend(ncol=3, loc='lower left', bbox_to_anchor=(0, 1.1), fontsize=8)
    fig.tight_layout()
    fig.subplots_adjust(wspace=0.45)
    fig.savefig(FIG / 'fig3_importance.png', dpi=200)
    plt.close(fig)


def fig_typei():
    """Fig 4: false alarms for a correct simulator, by how input models are handled."""
    v1 = json.loads((RES / 'e0_partC_v1_4variants.json').read_text())
    v2 = json.loads((RES / 'e0_partC.json').read_text())
    rows = [('True\nparameters', v1, 'true_model'), ('Fitted,\nno correction', v1, 'fitted_model'),
            ('Bootstrap\nmixture', v1, 'fitted_bootstrap'),
            ('Calibrated\nnull (v1)', v1, 'fitted_bootstrap_calibrated'),
            ('Calibrated\nnull (final)', v2, 'fitted_bootstrap_calibrated')]
    fig, ax = plt.subplots(figsize=(7.2, 2.6))
    x = np.arange(len(rows))
    for k, (out, c) in enumerate([('Y1 mean time in system', BLUE), ('Y2 Server 2 busy fraction', ORANGE)]):
        rates = np.array([d['summary'][v][out]['holm_family_reject_rate'] for _, d, v in rows])
        Ms = np.array([d['M'] for _, d, _ in rows])
        se = np.sqrt(rates * (1 - rates) / Ms)
        ax.bar(x + (k - 0.5) * 0.36, rates, width=0.34, color=c, edgecolor=SURFACE, linewidth=2,
               label=out.split(' ', 1)[0] + ': ' + out.split(' ', 1)[1])
        ax.errorbar(x + (k - 0.5) * 0.36, rates, yerr=1.96 * se, fmt='none', ecolor=INK2, lw=1, capsize=2)
    ax.axhline(0.05, color=INK, ls='--', lw=1)
    ax.set_xlim(-0.6, len(rows) + 0.15)
    ax.text(len(rows) + 0.12, 0.053, 'nominal\n5%', ha='right', va='bottom', fontsize=8, color=INK)
    ax.set_xticks(x, [r[0] for r in rows], fontsize=8)
    ax.set_ylabel('False-alarm rate\n(Holm family)')
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.yaxis.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.0), ncol=2, fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG / 'fig4_false_alarms.png', dpi=200)
    plt.close(fig)


if __name__ == '__main__':
    for f in (fig_pit, fig_wtable, fig_importance, fig_typei):
        f()
    print('saved to', FIG)
