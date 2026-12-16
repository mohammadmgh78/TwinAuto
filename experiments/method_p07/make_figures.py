"""Figures of the P07 case-1 runs: accuracy, cost, tokens, time.

  python -I experiments/method_p07/make_figures.py      # -> results/agent_runs_p07/figures/*.png
"""
import csv
import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / 'results' / 'agent_runs_p07'
FIG = OUT / 'figures'
RUNS = {'A': 'P07_L1_replay_rep1', 'B': 'P07_L1_review_rep1'}
NAME = {'A': 'A: our framework', 'B': 'B: LLM review'}
COL = {'A': '#2a78d6', 'B': '#eb6834'}
INK, INK2, GRID, SURF = '#0b0b0b', '#52514e', '#e4e3df', '#fcfcfb'
plt.rcParams.update({'font.size': 10, 'axes.edgecolor': INK2, 'axes.labelcolor': INK2, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.facecolor': SURF, 'axes.facecolor': SURF, 'axes.titlesize': 11,
                     'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'legend.frameon': False})


def num(v):
    return float(v) if v not in (None, '') else 0.0


rows = list(csv.DictReader(open(OUT / 'results.csv', encoding='utf8')))
post = {a: json.loads((OUT / r / 'post.json').read_text()) for a, r in RUNS.items()}
steps = {a: json.loads((OUT / r / 'steps.json').read_text(encoding='utf8')) for a, r in RUNS.items()}
FIG.mkdir(exist_ok=True)


def grid(ax):
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def bars(ax, labels, vals, fmt, title, ylabel=None, ymax=None):
    """One bar per arm per group, values written above."""
    w = 0.36
    for i, a in enumerate('AB'):
        xs = [g + (i - 0.5) * w for g in range(len(labels))]
        b = ax.bar(xs, vals[a], w - 0.04, color=COL[a], label=NAME[a], edgecolor=SURF, linewidth=1)
        for x, v in zip(xs, vals[a]):
            ax.text(x, v, fmt(v), ha='center', va='bottom', fontsize=9, color=INK)
    ax.set_xticks(range(len(labels)), labels)
    ax.set_title(title)
    if ylabel:
        ax.set_ylabel(ylabel)
    top = max(max(vals['A']), max(vals['B']))
    ax.set_ylim(0, ymax or (top * 1.18 if top else 1))
    grid(ax)


# ---------------------------------------------------------------- 1. accuracy
fig, ax = plt.subplots(1, 3, figsize=(13, 4.2))
for a in 'AB':
    m = [s['mismatch_steps'] for s in post[a]['scores']]
    ax[0].plot(range(1, len(m) + 1), m, '-o', color=COL[a], lw=2, ms=8, label=NAME[a])
    ax[0].annotate(f'{m[-1]}', (len(m), m[-1]), textcoords='offset points', xytext=(10, -4), color=INK, fontsize=10)
ax[0].set_xticks([1, 2], ['round 1', 'round 2 (final)'])
ax[0].set_xlim(0.7, 2.4)
ax[0].set_ylim(-10, 190)
ax[0].set_title('Logic mismatches, days 1–15')
ax[0].set_ylabel('steps where the model did something\nthe real system did not')
grid(ax[0])
ax[0].legend(loc='center left')
bars(ax[1], ['days 1–15\n(final model)', 'held out\ndays 16–30'],
     {a: [post[a]['scores'][-1]['mismatch_steps'], post[a]['heldout']['mismatch_steps']] for a in 'AB'},
     lambda v: f'{v:.0f}', 'Final model: logic mismatches')
bars(ax[2], ['days 1–15\n(final model)', 'held out\ndays 16–30'],
     {a: [post[a]['scores'][-1]['rejections'], post[a]['heldout']['rejections']] for a in 'AB'},
     lambda v: f'{v:.0f}', 'Final model: output tests rejected (of 14)', ymax=14)
fig.suptitle('Accuracy. A ends with the exact rule; B passes a wrong (random) rule that the output tests barely notice',
             x=0.01, ha='left', fontsize=12, color=INK)
fig.tight_layout()
fig.savefig(FIG / 'F1_accuracy.png', dpi=150)

# ---------------------------------------------------------------- 2. output fit
fig, ax = plt.subplots(figsize=(6.5, 4))
for i, a in enumerate('AB'):
    for g, v in enumerate(post[a]['crps_ratio']):
        x = g + (i - 0.5) * 0.3
        ax.plot(x, v, 'o', ms=11, color=COL[a], label=NAME[a] if g == 0 else None)
        ax.text(x, v - 0.006, f'{v:.3f}', ha='center', va='top', fontsize=9, color=INK)
ax.axhline(1, color=INK2, lw=1, ls='--')
ax.text(1.55, 1.002, 'true-logic model = 1', ha='right', va='bottom', color=INK2, fontsize=9)
ax.set_xticks([0, 1], ['y1 (Premium wait)', 'y2 (Standard wait)'])
ax.set_xlim(-0.6, 1.6)
ax.set_ylim(0.95, 1.03)
ax.set_ylabel('CRPS / true-logic model (lower is better)')
ax.set_title('Held-out output error: both within 2% of the true-logic model')
grid(ax)
ax.legend(loc='upper left', ncol=2)
fig.tight_layout()
fig.savefig(FIG / 'F2_output_fit.png', dpi=150)

# ---------------------------------------------------------------- 3. cost
agents = ['collector', 'builder', 'reviewer']
cost = {a: [sum(num(r['cost_usd']) for r in rows if r['arm'] == a and r['actor'] == g) for g in agents] for a in 'AB'}
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={'width_ratios': [1, 2.2]})
bars(ax[0], ['total'], {a: [sum(cost[a])] for a in 'AB'}, lambda v: f'${v:.4f}', 'Total cost (USD)')
bars(ax[1], ['collector', 'builder', 'LLM reviewer\n(B only; A\'s test is code)'], cost,
     lambda v: f'${v:.3f}' if v else '$0', 'Cost by agent (USD), all rounds')
ax[0].legend(loc='upper left')
fig.tight_layout()
fig.savefig(FIG / 'F3_cost.png', dpi=150)

# ---------------------------------------------------------------- 4. tokens (small multiples: different scales)
kinds = [('output_tokens', 'Output tokens'), ('cache_read_tokens', 'Cache-read tokens'),
         ('cache_write_tokens', 'Cache-write tokens'), ('input_tokens', 'Input tokens (not cached)'),
         ('tool_calls', 'Tool calls'), ('api_calls', 'API calls')]
fig, ax = plt.subplots(2, 3, figsize=(13, 7))
for k, (key, lab) in zip(ax.flat, kinds):
    v = {a: [sum(num(r[key]) for r in rows if r['arm'] == a)] for a in 'AB'}
    bars(k, [''], v, lambda x: f'{x:,.0f}', lab)
    k.set_xticks([])
ax[0, 0].legend(loc='upper left')
fig.suptitle('Tokens and calls, both rounds, all agents', x=0.01, ha='left', fontsize=12, color=INK)
fig.tight_layout()
fig.savefig(FIG / 'F4_tokens.png', dpi=150)

# ---------------------------------------------------------------- 5. time line
fig, ax = plt.subplots(figsize=(13, 3.6))


def ts(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


t0 = min(ts(e['start']) for a in 'AB' for e in steps[a]['sequence'] if e['start'])
SHORT = {'collector': 'collector', 'builder': 'builder', 'test': 'our test', 'free runs': '', 'reviewer': 'reviewer'}
for y, a in enumerate('BA'):
    for e in steps[a]['sequence']:
        if not e['start']:
            continue
        s, f = (ts(e['start']) - t0) / 60, (ts(e['end']) - t0) / 60
        program = e['kind'] != 'agent'
        ax.barh(y, f - s, left=s, height=0.62, color=SURF if program else COL[a], edgecolor=COL[a], lw=1.5,
                hatch='//' if program else None)
        if SHORT[e['actor']] and f - s > 0.5:
            ax.text((s + f) / 2, y, (f"{SHORT[e['actor']]} {e['round']}" if f - s > 2.2 else f"{SHORT[e['actor']][:4]}.{e['round']}"), ha='center', va='center', fontsize=8.5,
                    color=INK if program else 'white')
    end = steps[a]['minutes']
    ax.text(end + 0.3, y, f'{end:.1f} min', va='center', color=INK, fontsize=9)
ax.set_yticks([0, 1], [NAME['B'], NAME['A']])
ax.set_xlabel('minutes from the start (both runs ran at the same time); hatched = program, solid = LLM agent')
ax.set_xlim(0, 29)
ax.xaxis.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
ax.set_title('Time line of each run, in the order the steps ran')
fig.tight_layout()
fig.savefig(FIG / 'F5_timeline.png', dpi=150)

# ---------------------------------------------------------------- 6. cost and accuracy together
fig, ax = plt.subplots(figsize=(6.5, 4.6))
for a in 'AB':
    c = sum(cost[a])
    m = post[a]['heldout']['mismatch_steps']
    ax.scatter(c, m, s=160, color=COL[a], edgecolor=SURF, linewidth=2, zorder=3)
    ax.annotate(f"{NAME[a]}\n${c:.4f}, {m} mismatches", (c, m), textcoords='offset points',
                xytext=(12, -6 if a == 'A' else -26), fontsize=9, color=INK)
ax.set_xlim(0, 0.2)
ax.set_ylim(-15, 180)
ax.set_xlabel('total cost (USD)')
ax.set_ylabel('held-out logic mismatches (days 16–30)')
ax.set_title('Cost against accuracy (lower left is better)')
ax.grid(True, color=GRID, lw=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(FIG / 'F6_cost_vs_accuracy.png', dpi=150)

# ---------------------------------------------------------------- 7. final accuracy = subtrace-conditional tests rejected
TOK = ('input_tokens', 'output_tokens', 'cache_read_tokens', 'cache_write_tokens')
res = {a: {'rej_h': post[a]['heldout']['rejections'], 'rej_r': post[a]['scores'][-1]['rejections'],
           'cost': sum(cost[a]), 'min': steps[a]['minutes'],
           'tok': sum(num(r[k]) for r in rows if r['arm'] == a for k in TOK) / 1e6,
           'out': sum(num(r['output_tokens']) for r in rows if r['arm'] == a) / 1e3} for a in 'AB'}
panels = [('cost', 'total cost (USD)', lambda v: f'${v:.4f}', (0, 0.2)),
          ('min', 'total time (min), both rounds, incl. the checker', lambda v: f'{v:.1f} min', (0, 30)),
          ('tok', 'total tokens (millions): input + output + cache read + cache write', lambda v: f'{v:.2f}M', (0, 4.5)),
          ('out', 'output tokens (thousands)', lambda v: f'{v:.0f}k', (0, 180))]
fig, ax = plt.subplots(1, 4, figsize=(16, 4.3), sharey=True)
for k, (key, lab, fmt, xl) in zip(ax, panels):
    for a in 'AB':
        x, y = res[a][key], res[a]['rej_h']
        k.scatter(x, y, s=170, color=COL[a], edgecolor=SURF, linewidth=2, zorder=3, label=NAME[a])
        k.annotate(fmt(x), (x, y), textcoords='offset points', xytext=(0, 12), ha='center', fontsize=9, color=INK)
    k.set_xlim(*xl)
    k.set_xlabel(lab, fontsize=9)
    k.grid(True, color=GRID, lw=0.8)
    k.set_axisbelow(True)
ax[0].set_ylim(-0.5, 14.5)
ax[0].set_yticks(range(0, 15, 2))
ax[0].set_ylabel('subtrace-conditional tests rejected\n(of 14, held-out days 16–30; lower is better)')
ax[0].legend(loc='upper left')
for k, t in zip(ax, ['Cost', 'Time', 'Tokens (all)', 'Output tokens']):
    k.set_title(t)
fig.suptitle('Final models: accuracy (subtrace-conditional tests rejected) against cost, time and tokens. '
             f"Days 1–15: A {res['A']['rej_r']}, B {res['B']['rej_r']} rejected.",
             x=0.01, ha='left', fontsize=12, color=INK)
fig.tight_layout()
fig.savefig(FIG / 'F7_rejections_vs_cost_time_tokens.png', dpi=150)
print('written', sorted(p.name for p in FIG.glob('*.png')))
