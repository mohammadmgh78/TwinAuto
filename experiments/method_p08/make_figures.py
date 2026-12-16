"""Figures of the P08 case-1 runs (two runs per approach): accuracy against cost, time and tokens.

  python -I experiments/method_p08/make_figures.py      # -> results/agent_runs_p08/figures/*.png
"""
import csv
import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / 'results' / 'agent_runs_p08'
FIG = OUT / 'figures'
NAME = {'A': 'A: our framework', 'B': 'B: LLM review'}
COL = {'A': '#2a78d6', 'B': '#eb6834'}
MARK = {'1': 'o', '2': 's', '3': '^'}
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
N_TESTS = 32
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK2, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.facecolor': SURF, 'axes.facecolor': SURF, 'axes.titlesize': 11,
                     'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'legend.frameon': False})


def num(v):
    return float(v) if v not in (None, '') else 0.0


rows = list(csv.DictReader(open(OUT / 'results.csv', encoding='utf8')))
runs = sorted({r['run'] for r in rows})
arm = {r: 'A' if '_replay_' in r else 'B' for r in runs}
rep = {r: r.rsplit('rep', 1)[1] for r in runs}
post = {r: json.loads((OUT / r / 'post.json').read_text()) for r in runs}
steps = {r: json.loads((OUT / r / 'steps.json').read_text(encoding='utf8')) for r in runs}
TOK = ('input_tokens', 'output_tokens', 'cache_read_tokens', 'cache_write_tokens')
res = {}
for r in runs:
    mine = [x for x in rows if x['run'] == r]
    res[r] = {'cost': sum(num(x['cost_usd']) for x in mine), 'min': steps[r]['minutes'],
              'tok': sum(num(x[k]) for x in mine for k in TOK) / 1e6,
              'out': sum(num(x['output_tokens']) for x in mine) / 1e3,
              'rej_h': post[r]['heldout']['rejections'], 'rej_r': post[r]['scores'][-1]['rejections'],
              'mis_h': post[r]['heldout']['mismatch_steps'], 'mis_r': post[r]['scores'][-1]['mismatch_steps'],
              'rounds': len(post[r]['scores'])}
FIG.mkdir(exist_ok=True)


def label(r):
    return f"{NAME[arm[r]]}, run {rep[r]}"


def scatter(ax, key, ykey, fmt):
    for r in runs:
        x, y = res[r][key], res[r][ykey]
        ax.scatter(x, y, s=150, marker=MARK[rep[r]], color=COL[arm[r]], edgecolor=SURF, linewidth=1.5, zorder=3,
                   label=label(r))
        i = runs.index(r)
        ax.annotate(fmt(x), (x, y), textcoords='offset points', xytext=((-14, 12), (14, 12), (-14, 26), (14, 26))[i % 4],
                    ha='center', fontsize=8.5, color=INK)
    ax.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_xlim(0, max(res[r][key] for r in runs) * 1.3)


# ---------------------------------------------------------------- 1. the main figure: tests rejected against resources
panels = [('cost', 'total cost (USD)', lambda v: f'${v:.3f}', 'Cost'),
          ('min', 'total time (min), all rounds, incl. the checker', lambda v: f'{v:.1f}', 'Time'),
          ('tok', 'total tokens (millions): input + output + cache read + cache write', lambda v: f'{v:.2f}M', 'Tokens (all)'),
          ('out', 'output tokens (thousands)', lambda v: f'{v:.0f}k', 'Output tokens')]
fig, ax = plt.subplots(1, 4, figsize=(17, 4.6), sharey=True)
for k, (key, lab, fmt, title) in zip(ax, panels):
    scatter(k, key, 'rej_h', fmt)
    k.set_xlabel(lab, fontsize=9)
    k.set_title(title)
top = max(res[r]['rej_h'] for r in runs)
ax[0].set_ylim(-1, max(N_TESTS, top) + 1)
ax[0].set_ylabel(f'subtrace-conditional tests rejected\n(of {N_TESTS}, held-out days 16–30; lower is better)')
ax[0].legend(loc='upper left', fontsize=8.5)
fig.suptitle('Final models: accuracy (subtrace-conditional tests rejected) against cost, time and tokens',
             x=0.01, ha='left', fontsize=12, color=INK)
fig.tight_layout()
fig.savefig(FIG / 'F1_rejections_vs_cost_time_tokens.png', dpi=150)

# ---------------------------------------------------------------- 2. accuracy per run
fig, ax = plt.subplots(1, 2, figsize=(13, 4.3))
w = 0.8 / len(runs)
for i, r in enumerate(runs):
    for k, (keys, ttl) in enumerate([(('rej_r', 'rej_h'), f'Tests rejected (of {N_TESTS})'),
                                      (('mis_r', 'mis_h'), 'Logic mismatches (step replay)')]):
        xs = [g - 0.4 + w * (i + 0.5) for g in range(2)]
        v = [res[r][x] for x in keys]
        ax[k].bar(xs, v, w * 0.92, color=COL[arm[r]], alpha=1.0 if rep[r] == '1' else 0.6, label=label(r),
                  edgecolor=SURF)
        for x, y in zip(xs, v):
            ax[k].text(x, y, f'{y}', ha='center', va='bottom', fontsize=8.5, color=INK)
        ax[k].set_xticks([0, 1], ['days 1–15 (final model)', 'held out, days 16–30'])
        ax[k].set_title(ttl)
        ax[k].yaxis.grid(True, color=GRID, lw=0.8)
        ax[k].set_axisbelow(True)
ax[0].set_ylim(0, N_TESTS)
ax[0].legend(loc='upper left', fontsize=8.5)
fig.suptitle('Accuracy of each final model (lighter bar = run 2)', x=0.01, ha='left', fontsize=12, color=INK)
fig.tight_layout()
fig.savefig(FIG / 'F2_accuracy_per_run.png', dpi=150)

# ---------------------------------------------------------------- 3. tests rejected by round
fig, ax = plt.subplots(figsize=(7, 4.2))
for r in runs:
    v = [s['rejections'] for s in post[r]['scores']]
    ax.plot(range(1, len(v) + 1), v, marker=MARK[rep[r]], color=COL[arm[r]], lw=2, ms=8, label=label(r),
            ls='-' if rep[r] == '1' else '--')
ax.set_xlabel('round')
ax.set_ylabel(f'tests rejected (of {N_TESTS}), days 1–15')
ax.set_title('Tests rejected after each round (scored the same way for both)')
ax.set_xticks(range(1, max(res[r]['rounds'] for r in runs) + 1))
ax.set_ylim(-1, N_TESTS)
ax.grid(True, color=GRID, lw=0.8)
ax.legend(fontsize=8.5)
fig.tight_layout()
fig.savefig(FIG / 'F3_rejections_by_round.png', dpi=150)

# ---------------------------------------------------------------- 4. time lines


def ts(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


SHORT = {'collector': 'coll.', 'builder': 'build.', 'test': 'test', 'free runs': '', 'reviewer': 'review.'}
fig, ax = plt.subplots(figsize=(15, 1 + 0.9 * len(runs)))
for y, r in enumerate(reversed(runs)):
    seq = [e for e in steps[r]['sequence'] if e['start']]
    t0 = ts(seq[0]['start'])
    for e in seq:
        s, f = (ts(e['start']) - t0) / 60, (ts(e['end']) - t0) / 60
        program = e['kind'] != 'agent'
        ax.barh(y, f - s, left=s, height=0.62, color=SURF if program else COL[arm[r]], edgecolor=COL[arm[r]], lw=1.2,
                hatch='//' if program else None)
        if SHORT[e['actor']] and f - s > 1.2:
            ax.text((s + f) / 2, y, f"{SHORT[e['actor']]}{e['round']}", ha='center', va='center', fontsize=7.5,
                    color=INK if program else 'white')
    ax.text((ts(seq[-1]['end']) - t0) / 60 + 0.4, y, f"{res[r]['min']:.1f} min", va='center', fontsize=9, color=INK)
ax.set_yticks(range(len(runs)), [label(r) for r in reversed(runs)])
ax.set_xlabel('minutes from the start of each run; hatched = program (our test or the free runs), solid = LLM agent')
ax.xaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.set_title('Time line of each run')
fig.tight_layout()
fig.savefig(FIG / 'F4_timeline.png', dpi=150)

# ---------------------------------------------------------------- 5. cost by agent
agents = ['collector', 'builder', 'reviewer']
fig, ax = plt.subplots(figsize=(9, 4.3))
for i, r in enumerate(runs):
    xs = [g - 0.4 + w * (i + 0.5) for g in range(3)]
    v = [sum(num(x['cost_usd']) for x in rows if x['run'] == r and x['actor'] == g) for g in agents]
    ax.bar(xs, v, w * 0.92, color=COL[arm[r]], alpha=1.0 if rep[r] == '1' else 0.6, label=label(r), edgecolor=SURF)
    for x, y in zip(xs, v):
        ax.text(x, y, f'${y:.3f}' if y else '$0', ha='center', va='bottom', fontsize=8, color=INK)
ax.set_xticks(range(3), ['collector', 'builder', "LLM reviewer (B only;\nA's test is code)"])
ax.set_title('Cost by agent (USD), all rounds')
ax.yaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.legend(fontsize=8.5)
fig.tight_layout()
fig.savefig(FIG / 'F5_cost_by_agent.png', dpi=150)
print('written', sorted(p.name for p in FIG.glob('*.png')))
print(json.dumps(res, indent=1))
