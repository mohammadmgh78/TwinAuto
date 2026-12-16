"""Compare the two arms of the stacked-error experiment: correctness, time and tokens.

Usage (after stack_experiment.py post and usage):
  python -I experiments/method_p01_full/stack_analysis.py p01n
Writes runs.csv (one row per pipeline) and summary.md to results/agent_runs_<set>/.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

SET = sys.argv[1] if len(sys.argv) > 1 else 'p01n'
PRE = SET.upper()
OUT = Path(__file__).resolve().parent.parent.parent / 'results' / f'agent_runs_{SET}'
PLANTED = {'p01n': {1: {'L4'}, 2: {'L4', 'service'}, 3: {'L4', 'service', 'L1'}},
           'p01s': {1: {'L4'}, 2: {'L4', 'L2'}, 3: {'L4', 'L2', 'L1'}}}[SET]
TOK = ['input_tokens', 'output_tokens', 'thinking_tokens', 'cache_read_tokens', 'cache_write_tokens']
turns = pd.read_csv(OUT / 'usage_turns.csv')
tests = pd.read_csv(OUT / 'usage_tests.csv')

rows = []
for d in sorted(OUT.glob(f'{PRE}_L*_rep*')):
    post, rounds = json.loads((d / 'post.json').read_text()), json.loads((d / 'rounds.json').read_text())
    meta = json.loads((d / 'meta.json').read_text())
    lv, arm, rep = int(d.name.split('_L')[1][0]), d.name.split('_')[2], int(d.name[-1])
    last = post['scores'][-1]
    counts = last.get('replay_counts') or {}
    logic_ok, stats_ok = last.get('mismatch_steps') == 0, last.get('rejections') == 0
    first = next((i + 1 for i, s in enumerate(post['scores']) if s.get('mismatch_steps') == 0 and s.get('rejections') == 0), None)
    t = turns[turns.pipeline == d.name]
    r = {'pipeline': d.name, 'level': lv, 'arm': arm, 'rep': rep, 'rounds': len(rounds), 'status': meta['status'],
         'logic_ok': logic_ok, 'tests_ok': stats_ok, 'first_correct_round': first,
         'wrong_left': ' '.join(k for k, v in counts.items() if v and k in PLANTED[lv]),
         'broken': ' '.join(k for k, v in counts.items() if v and k not in PLANTED[lv]),
         'claimed_done': bool(rounds[-1]['report_clean']),
         'heldout_mismatch': post.get('heldout', {}).get('mismatch_steps'),
         'heldout_rejections': post.get('heldout', {}).get('rejections'),
         'crps_y1': (post.get('crps_ratio') or [None, None])[0], 'crps_y2': (post.get('crps_ratio') or [None, None])[1],
         'wall_min': (meta['end'] - meta['start']) / 60,
         'collector_min': sum(x['collector']['seconds'] for x in rounds) / 60,
         'builder_min': sum(x['builder']['seconds'] for x in rounds) / 60,
         'checker_min': sum(x['checker_seconds'] for x in rounds) / 60,
         'api_min': t.api_s.sum() / 60, 'tool_min': t.tool_s.sum() / 60,
         'api_calls': t.api_calls.sum(), 'tool_calls': t.tool_calls.sum(), 'cost_usd': t.cost_usd.sum(),
         'retries': int((t['try'] > 1).sum())}
    for who in ('collector', 'builder', 'reviewer'):
        r[f'{who}_cost'] = t[t.agent == who].cost_usd.sum()
        for k in TOK:
            r[f'{who}_{k}'] = t[t.agent == who][k].sum()
    for k in TOK:
        r[k] = t[k].sum()
    q = tests[(tests.pipeline == d.name) & tests.in_loop]
    for k in ('replay_wall_s', 'replay_cpu_s', 'subtrace_wall_s', 'subtrace_cpu_s'):
        r['test_' + k] = q[k].sum()
    rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(OUT / 'runs.csv', index=False)
R['correct'] = R.logic_ok & R.tests_ok & R.claimed_done
R['false_done'] = R.claimed_done & ~(R.logic_ok & R.tests_ok)

pd.set_option('display.width', 250, 'display.max_columns', 60)
print(R[['pipeline', 'rounds', 'correct', 'false_done', 'first_correct_round', 'wrong_left', 'broken', 'heldout_mismatch',
         'heldout_rejections', 'crps_y1', 'wall_min', 'cost_usd', 'retries']].round(3).to_string(index=False))


def med(v):
    return f'{np.median(v):,.1f}' if np.median(v) < 100 else f'{np.median(v):,.0f}'


L = [f'# Arms compared, set {SET}\n', 'A = replay (our test), B = review (LLM reviewer). Medians per run.\n']
L += ['| Level | Arm | Correct and stopped | False done | Rounds | Wall min | Checker min | Cost $ | Input | Output | of which thinking | Cache read | Cache write |',
      '|' + '---|' * 13]
for lv in (1, 2, 3, 'all'):
    for arm in ('replay', 'review'):
        g = R[(R.arm == arm) & ((R.level == lv) if lv != 'all' else True)]
        L.append(f'| {lv} | {"A" if arm == "replay" else "B"} | {g.correct.sum()}/{len(g)} | {g.false_done.sum()} | '
                 f'{", ".join(map(str, g.rounds)) if lv != "all" else med(g.rounds)} | {med(g.wall_min)} | {med(g.checker_min)} | '
                 f'{g.cost_usd.median():.3f} | {med(g.input_tokens)} | {med(g.output_tokens)} | {med(g.thinking_tokens)} | '
                 f'{med(g.cache_read_tokens)} | {med(g.cache_write_tokens)} |')
A, B = R[R.arm == 'replay'], R[R.arm == 'review']
L.append('\n| Agent | Arm | Cost $ | Input | Output | Thinking | Cache read | Cache write |\n|---|---|---|---|---|---|---|---|')
for who in ('collector', 'builder', 'reviewer'):
    for arm, g in (('A', A), ('B', B)):
        if who == 'reviewer' and arm == 'A':
            continue
        L.append(f'| {who} | {arm} | {g[who + "_cost"].median():.4f} | ' + ' | '.join(med(g[f'{who}_{k}']) for k in TOK) + ' |')
L.append('\nMann-Whitney two-sided p-values (A against B, all 9 runs per arm; levels are mixed, so these are descriptive):\n')
for k in ['wall_min', 'checker_min', 'cost_usd'] + TOK + ['api_calls', 'tool_calls']:
    L.append(f'- {k}: A median {A[k].median():.4g}, B median {B[k].median():.4g}, ratio B/A {B[k].median() / max(A[k].median(), 1e-9):.2f}, '
             f'p = {stats.mannwhitneyu(A[k], B[k]).pvalue:.3f}')
L.append(f'\nOur test per run (A, median): step replay {A.test_replay_wall_s.median():.2f} s wall, {A.test_replay_cpu_s.median():.2f} s CPU; '
         f'output tests {A.test_subtrace_wall_s.median():.0f} s wall, {A.test_subtrace_cpu_s.median():.0f} s CPU.')
L.append(f'\nTotals: A ${A.cost_usd.sum():.2f}, B ${B.cost_usd.sum():.2f}; wall-clock sum A {A.wall_min.sum():.0f} min, B {B.wall_min.sum():.0f} min.')
(OUT / 'summary.md').write_text('\n'.join(L), encoding='utf8')
sys.stdout.reconfigure(encoding='utf-8')
print('\n'.join(L))
