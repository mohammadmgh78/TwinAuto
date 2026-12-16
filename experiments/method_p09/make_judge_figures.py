"""Figures of the LLM judge scores (out of 10) of the final P09 models, against cost, time and tokens.

  python -I experiments/method_p09/make_judge_figures.py     # -> results/agent_runs_p09/figures/F6_*, F7_*
"""
import csv
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / 'results' / 'agent_runs_p09'
FIG = OUT / 'figures'
NAME = {'A': 'A: our framework, first version', 'A2': 'A2: our framework, directed', 'B': 'B: LLM review'}
COL = {'A': '#9ec5ef', 'A2': '#1c5fb8', 'B': '#eb6834'}
MARK = {'1': 'o', '2': 's'}
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
PARTS = (('arrivals', 2), ('service', 3), ('agent3', 4), ('mechanics', 1))
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK2, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.facecolor': SURF, 'axes.facecolor': SURF, 'axes.titlesize': 11,
                     'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'legend.frameon': False})


def num(v):
    return float(v) if v not in (None, '') else 0.0


rows = list(csv.DictReader(open(OUT / 'results.csv', encoding='utf8')))
judge = list(csv.DictReader(open(OUT / 'judge' / 'scores.csv', encoding='utf8')))
runs = sorted({r['run'] for r in rows})
arm = {r: 'A2' if '_replay2_' in r else 'A' if '_replay_' in r else 'B' for r in runs}
rep = {r: r.rsplit('rep', 1)[1] for r in runs}
steps = {r: json.loads((OUT / r / 'steps.json').read_text(encoding='utf8')) for r in runs}
TOK = ('input_tokens', 'output_tokens', 'cache_read_tokens', 'cache_write_tokens')
res = {}
for r in runs:
    mine = [x for x in rows if x['run'] == r]
    sc = [float(x['total']) for x in judge if x['run'] == r]
    res[r] = {'cost': sum(num(x['cost_usd']) for x in mine), 'min': steps[r]['minutes'],
              'tok': sum(num(x[k]) for x in mine for k in TOK) / 1e6,
              'out': sum(num(x['output_tokens']) for x in mine) / 1e3,
              'score': statistics.mean(sc), 'lo': min(sc), 'hi': max(sc),
              'parts': {k: statistics.mean(float(x[k]) for x in judge if x['run'] == r) for k, _ in PARTS}}


def label(r):
    return f"{NAME[arm[r]]}, run {rep[r]}"


# ---------------------------------------------------------------- 6. judge score against resources
panels = [('cost', 'total cost (USD)', lambda v: f'${v:.2f}', 'Cost'),
          ('min', 'total time (min), all rounds, incl. the checker', lambda v: f'{v:.1f} min', 'Time'),
          ('tok', 'total tokens (millions): input + output + cache read + cache write', lambda v: f'{v:.2f}M',
           'Tokens (all)'),
          ('out', 'output tokens (thousands)', lambda v: f'{v:.0f}k', 'Output tokens')]
fig, ax = plt.subplots(1, 4, figsize=(17, 4.6), sharey=True)
for k, (key, lab, fmt, title) in zip(ax, panels):
    for i, r in enumerate(runs):
        x, y = res[r][key], res[r]['score']
        k.errorbar(x, y, yerr=[[y - res[r]['lo']], [res[r]['hi'] - y]], fmt='none', ecolor=COL[arm[r]], lw=1.5,
                   capsize=4, zorder=2)
        k.scatter(x, y, s=150, marker=MARK[rep[r]], color=COL[arm[r]], edgecolor=SURF, linewidth=1.5, zorder=3,
                  label=label(r))
        order = sorted(runs, key=lambda q: res[q][key]).index(r)
        off, ha = ((0, (16, -18, 30, -32, 44, -46)[order % 6]), 'center')
        k.annotate(f"{y:.1f} / {fmt(x)}", (x, y), textcoords='offset points', xytext=off, ha=ha, va='center',
                   fontsize=8.5, color=INK)
    k.grid(True, color=GRID, lw=0.8)
    k.set_axisbelow(True)
    k.set_xlim(0, max(res[r][key] for r in runs) * 1.3)
    k.set_xlabel(lab, fontsize=9)
    k.set_title(title)
ax[0].set_ylim(0, 10.5)
ax[0].set_ylabel('LLM judge score of the final model\n(out of 10, against the true system; higher is better)')
ax[0].legend(loc='lower left', fontsize=8.5)
agree = all(res[r]['lo'] == res[r]['hi'] for r in runs)
fig.suptitle('Final models: LLM judge score against cost, time and tokens (3 blind Haiku judges per model; '
             + ('all 3 gave the same score to every model)' if agree else 'bar = range)'),
             x=0.01, ha='left', fontsize=12, color=INK)
fig.tight_layout()
fig.savefig(FIG / 'F6_judge_score_vs_cost_time_tokens.png', dpi=150)

# ---------------------------------------------------------------- 7. judge score by part
fig, ax = plt.subplots(figsize=(11, 4.4))
w = 0.8 / len(runs)
for i, r in enumerate(runs):
    xs = [g - 0.4 + w * (i + 0.5) for g in range(len(PARTS))]
    v = [res[r]['parts'][k] / p for k, p in PARTS]
    ax.bar(xs, v, w * 0.92, color=COL[arm[r]], alpha=1.0 if rep[r] == '1' else 0.6, label=label(r), edgecolor=SURF)
    for x, y, (k, p) in zip(xs, v, PARTS):
        ax.text(x, y, f"{res[r]['parts'][k]:.1f}", ha='center', va='bottom', fontsize=8, color=INK)
ax.set_xticks(range(len(PARTS)), [f'{k}\n(of {p} points)' for k, p in PARTS])
ax.set_ylabel('share of the points (mean of 3 judges)')
ax.set_ylim(0, 1.12)
ax.set_title('Judge score by part of the model (lighter bar = run 2; numbers = points)')
ax.yaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.legend(fontsize=8.5, loc='lower left')
fig.tight_layout()
fig.savefig(FIG / 'F7_judge_score_by_part.png', dpi=150)
print(json.dumps(res, indent=1))
