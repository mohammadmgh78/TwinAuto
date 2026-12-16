"""Figures of the comparison (F1-F6), used by summarize_compare.py, which writes the tables and F7.

F1_rejected, F2_w2_truth, F4_mismatch: every run's held-out result against its cost, time and tokens.
F3_cost_by_agent: the cost of every run by agent. F5_by_problem, F6_tradeoff: the aggregates per problem and pooled.
Internal problem names: p08b = P1 (call centre), p09u = P2 (help desk), p10 = P3 (repair shop), p11 = P4 (clinic),
p12 = P5 (warehouse).
"""
import statistics
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

PROJECT = Path(__file__).resolve().parents[3]
OUT = PROJECT / 'results' / 'compare_2026-12-12'
PROBS = ('p08b', 'p09u', 'p10', 'p11', 'p12')
LABEL = {'p08b': 'P1', 'p09u': 'P2', 'p10': 'P3', 'p11': 'P4', 'p12': 'P5'}
SYS = {'p08b': 'P1 call centre', 'p09u': 'P2 help desk', 'p10': 'P3 repair shop', 'p11': 'P4 clinic',
       'p12': 'P5 warehouse'}
MARK = {'p08b': 'D', 'p09u': 'v', 'p10': 'o', 'p11': 's', 'p12': '^'}
NAME = {'twofix': 'Validation as feedback (ours)', 'reviewc': 'LLM review (logs, outputs and code)'}
COL = {'twofix': '#1c5fb8', 'reviewc': '#eb6834'}
SHORT = {'twofix': 'F', 'reviewc': 'R'}
# the accuracy measure of F2, F5 and F6: the distance to the true model
ACC = {'key': 'w2_rel', 'scatter': 'Distance to the true model (× noise floor, lower is better)',
       'file': 'F2_w2_truth', 'panel': 'Distance to the true model (× noise floor, log scale)',
       'mean': 'Median distance to the true model (× noise floor)', 'missing': 'not scored yet', 'how': 'median',
       'legend': 'median (cost, time, tokens, distance) or mean (tests) of the runs',
       'ticks': (1, 1.5, 2, 3)}


def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None




def figures(rows):
    fig_dir = OUT / 'figures'
    fig_dir.mkdir(parents=True, exist_ok=True)
    xs = (('cost_usd', 'Cost (US$)'), ('minutes', 'Wall time (min)'), ('total_tokens', 'Total tokens (M)'),
          ('output_tokens', 'Output tokens (k)'))
    for ykey, ylab, fname in (('heldout_rejected_of_12', 'Held-out tests rejected (of 12)', 'F1_rejected'),
                              (ACC['key'], ACC['scatter'], ACC['file']),
                              ('heldout_mismatch_steps', 'Held-out logic mismatch steps (log scale)', 'F4_mismatch')):
        fig, axes = plt.subplots(1, 4, figsize=(17, 4.4), sharey=True)
        for ax, (xk, xl) in zip(axes, xs):
            for r in rows:
                if r[ykey] is None:
                    continue
                x = r[xk] / (1e6 if xk == 'total_tokens' else 1e3 if xk == 'output_tokens' else 1)
                y = r[ykey] + 1 if ykey == 'heldout_mismatch_steps' else r[ykey]
                ax.scatter(x, y, color=COL[r['arm']], marker=MARK[r['internal']], s=70,
                           edgecolor='white', linewidth=1.2, zorder=3)
            if ykey == 'heldout_mismatch_steps' or (ykey == ACC['key'] and ACC.get('ticks')):
                ax.set_yscale('log')
            ax.set_xlabel(xl)
            ax.grid(alpha=.25)
            ax.spines[['top', 'right']].set_visible(False)
        axes[0].set_ylabel(ylab if ykey != 'heldout_mismatch_steps' else 'Held-out mismatch steps + 1 (log)')
        h = [plt.Line2D([], [], color=COL[a], marker='o', ls='', label=NAME[a]) for a in NAME] + \
            [plt.Line2D([], [], color='#555', marker=MARK[p], ls='', label=SYS[p]) for p in PROBS]
        fig.legend(handles=h, loc='upper center', ncol=7, frameon=False, bbox_to_anchor=(0.5, 1.06))
        fig.tight_layout()
        fig.savefig(fig_dir / f'{fname}.png', dpi=150, bbox_inches='tight')
        plt.close(fig)
    fig, axes = plt.subplots(1, 5, figsize=(22, 4.2), sharey=True)
    for ax, p in zip(axes, PROBS):
        rr = [r for r in rows if r['internal'] == p]
        lab = [SHORT[r['arm']] + str(r['rep']) for r in rr]
        bottom = [0.0] * len(rr)
        for who, c in (('cost_collector', '#7aa6d8'), ('cost_builder', '#2c4f7c'), ('cost_fixer', '#1a9e77'),
                       ('cost_reviewer', '#eb6834')):
            v = [r.get(who) or 0.0 for r in rr]
            ax.bar(lab, v, bottom=bottom, color=c, label=who.split('_')[1], edgecolor='white', linewidth=1)
            bottom = [b + x for b, x in zip(bottom, v)]
        ax.set_title(SYS[p])
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', alpha=.25)
    axes[0].set_ylabel('Cost (US$)')
    axes[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(fig_dir / 'F3_cost_by_agent.png', dpi=150)
    plt.close(fig)


SCALE = {'total_tokens': 1e6, 'output_tokens': 1e3}
INK, MUTED, GRID = '#222222', '#666666', '#e6e6e6'


def agg(vals, how):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return statistics.median(vals) if how == 'median' else statistics.mean(vals)


def _log_ticks(ax, ticks):
    ax.set_xscale('log')
    ax.set_xticks(ticks, [f'{t:g}' for t in ticks])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())


def aggregate_figures(rows):
    """Results aggregated over the three runs of each problem, and over all five problems (15 runs per approach).

    F5_by_problem: one row per problem plus the pooled row; in each row the upper lane is ours and the lower lane LLM review.
      Small dots are runs; large dots the median (cost, time, tokens, distance) or the mean (tests rejected).
      Exact logic is the share of runs with no held-out mismatch, as a bar labelled k/n.
    F6_tradeoff: the same aggregates as accuracy against effort; one marker per problem and approach, a grey line between
      the two approaches on the same problem, and a star for the pooled runs.
    """
    fig_dir = OUT / 'figures'
    groups = [(SYS[p], p, [r for r in rows if r['internal'] == p]) for p in PROBS] + [('All five', 'all', rows)]
    ypos = dict(zip([g for g, _, _ in groups], (6, 5, 4, 3, 2, 0.6)))
    arms = list(NAME)
    step = 0.34 if len(arms) == 2 else 0.25
    lane = {a: step * ((len(arms) - 1) / 2 - i) for i, a in enumerate(arms)}
    bar_h = 0.26 if len(arms) == 2 else 0.2

    panels = [('cost_usd', 'Cost per run (US$, log scale)', 'median', (0.05, 0.1, 0.2, 0.5, 1, 2)),
              ('minutes', 'Wall-clock time per run (min)', 'median', None),
              ('total_tokens', 'Tokens per run (M, log scale)', 'median', (1, 2, 5, 10, 20)),
              ('heldout_rejected_of_12', 'Held-out tests rejected (of 12)', 'mean', None),
              ('exact', 'Runs with exact logic on held-out days (%)', 'share', None),
              (ACC['key'], ACC['panel'], ACC.get('how', 'mean'), ACC.get('ticks'))]
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.4), sharey=True)
    for ax, (key, title, how, ticks) in zip(axes.flat, panels):
        for g, _, rr in groups:
            for arm in arms:
                mine = [r for r in rr if r['arm'] == arm]
                y = ypos[g] + lane[arm]
                if key == 'exact':
                    vals = [r['heldout_mismatch_steps'] for r in mine if r['heldout_mismatch_steps'] is not None]
                    k, n = sum(v == 0 for v in vals), len(vals)
                    if not n:
                        continue
                    ax.barh(y, 100 * k / n, height=bar_h, color=COL[arm], linewidth=0, zorder=2)
                    ax.text(100 * k / n + 2, y, f'{k}/{n}', va='center', fontsize=9, color=MUTED)
                    continue
                vals = [r[key] / SCALE.get(key, 1) for r in mine if r[key] is not None]
                if not vals:
                    if key == ACC['key']:
                        ax.text(0.02, y, ACC['missing'], va='center', fontsize=8, color=MUTED,
                                transform=ax.get_yaxis_transform())
                    continue
                for i, v in enumerate(vals):
                    ax.scatter(v, y + ((i % 3) - 1) * 0.045, s=14, color=COL[arm], alpha=.5, linewidth=0, zorder=2)
                ax.scatter(agg(vals, how), y, s=95, color=COL[arm], edgecolor='white', linewidth=1.6, zorder=3)
        if ticks:
            _log_ticks(ax, ticks)
        if key == 'exact':
            ax.set_xlim(0, 118)
            ax.set_xticks((0, 25, 50, 75, 100))
        ax.set_title(title, fontsize=11, loc='left', color=INK)
        ax.grid(axis='x', color=GRID, linewidth=.8)
        ax.set_axisbelow(True)
        ax.spines[['top', 'right', 'left']].set_visible(False)
        ax.spines['bottom'].set_color('#999999')
        ax.tick_params(axis='y', length=0, labelsize=10, labelcolor=INK)
        ax.tick_params(axis='x', labelsize=9, colors=MUTED)
        ax.axhline(1.3, color='#cccccc', linewidth=.8)
    axes[0, 0].set_yticks(list(ypos.values()), list(ypos))
    axes[0, 0].set_ylim(0.1, 6.55)
    h = [plt.Line2D([], [], color=COL[a], marker='o', ms=9, ls='', label=NAME[a]) for a in NAME]
    h += [plt.Line2D([], [], color='#888888', marker='o', ms=4, alpha=.6, ls='', label='one run'),
          plt.Line2D([], [], color='#888888', marker='o', ms=9, ls='',
                     label=ACC['legend'])]
    fig.legend(handles=h, loc='upper center', ncol=len(arms) + 2 if len(arms) == 2 else 3, frameon=False,
               bbox_to_anchor=(0.5, 1.035 if len(arms) == 2 else 1.06), fontsize=10)
    fig.tight_layout(h_pad=2.2)
    fig.savefig(fig_dir / 'F5_by_problem.png', dpi=150, bbox_inches='tight')
    plt.close(fig)

    xs = (('cost_usd', 'Median cost per run (US$, log scale)', (0.05, 0.1, 0.2, 0.5, 1)),
          ('minutes', 'Median wall-clock time per run (min)', None),
          ('total_tokens', 'Median tokens per run (M, log scale)', (1, 2, 5, 10)),
          ('output_tokens', 'Median output tokens per run (k)', None))
    ys = ((ACC['key'], ACC['mean']), ('heldout_rejected_of_12', 'Mean held-out tests rejected (of 12)'))
    fig, axes = plt.subplots(2, 4, figsize=(17, 8), sharey='row', sharex='col')
    for row, (yk, yl) in enumerate(ys):
        for col, (xk, xl, ticks) in enumerate(xs):
            ax = axes[row, col]
            for g, key, rr in groups:
                pts = {arm: (agg([r[xk] / SCALE.get(xk, 1) for r in rr if r['arm'] == arm], 'median'),
                             agg([r[yk] for r in rr if r['arm'] == arm],
                                 ACC.get('how', 'mean') if yk == ACC['key'] else 'mean')) for arm in reversed(arms)}
                pts = {a: v for a, v in pts.items() if None not in v}
                if len(pts) > 1:
                    ax.plot(*zip(*pts.values()), color='#bbbbbb', linewidth=1, zorder=1)
                for arm, (x, y) in pts.items():
                    ax.scatter(x, y, color=COL[arm], marker='*' if key == 'all' else MARK[key],
                               s=330 if key == 'all' else 85, edgecolor='white', linewidth=1.6, zorder=3)
            if ticks:
                _log_ticks(ax, ticks)
            ax.grid(color=GRID, linewidth=.8)
            ax.set_axisbelow(True)
            ax.spines[['top', 'right']].set_visible(False)
            ax.spines[['left', 'bottom']].set_color('#999999')
            ax.tick_params(labelsize=9, colors=MUTED)
            if row == 1:
                ax.set_xlabel(xl, color=INK)
        axes[row, 0].set_ylabel(yl, color=INK)
    h = [plt.Line2D([], [], color=COL[a], marker='o', ms=9, ls='', label=NAME[a]) for a in NAME]
    h += [plt.Line2D([], [], color='#555555', marker=MARK[p], ms=8, ls='', label=SYS[p]) for p in PROBS]
    h += [plt.Line2D([], [], color='#555555', marker='*', ms=14, ls='', label='All five (15 runs each)')]
    fig.legend(handles=h, loc='upper center', ncol=len(arms) + 6, frameon=False, bbox_to_anchor=(0.5, 1.04), fontsize=10)
    fig.tight_layout(h_pad=1.5)
    fig.savefig(fig_dir / 'F6_tradeoff.png', dpi=150, bbox_inches='tight')
    plt.close(fig)
