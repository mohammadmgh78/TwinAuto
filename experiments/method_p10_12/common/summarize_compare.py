"""Results of the comparison of our procedure ('twofix', validation as feedback with the logic fixer) and LLM review with
read access to the code ('reviewc'): P1-P5 with four errors each, 3 runs per arm and problem.

The figures F1-F6 are made by common/plots.py, plus F7 (held-out joint test) and the shared
first model of each problem as a reference row in the tables. Accuracy against the truth is the multivariate
Wasserstein distance to the true model (common/w2_truth.py, results/compare_2026-12-12/w2_<problem>.json). Writes
results/compare_2026-12-12/results.md, results.csv, stats.md, stats.json, figures/. The paper's numbers are made from
these files by paper_build/scripts/make_numbers.py.

    python -I -X utf8 common/summarize_compare.py
"""
import csv
import json
import statistics
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plots as S  # noqa: E402
from plots import PROJECT, OUT, PROBS, SYS, NAME, COL  # noqa: E402

PAIRS = (('twofix', 'reviewc'),)


def w2_scores(p):
    f = OUT / f'w2_{p}.json'
    return json.loads(f.read_text()) if f.exists() else {}


# The machine slept from 2026-12-11 22:49:14 to 2026-12-12 07:37:12 (local time; no log line in between, API unreachable
# on waking). Two rounds were in their checking step across it; the window is not counted in their time.
OUTAGE = (time.mktime((2026, 12, 11, 22, 49, 14, 0, 0, -1)), time.mktime((2026, 12, 12, 7, 37, 12, 0, 0, -1)))


def outage(r):
    return max(0.0, min(r['t_end'], OUTAGE[1]) - max(r['t_start'], OUTAGE[0]))


def rows_for(p):
    res = PROJECT / 'results' / f'agent_runs_{p}'
    f = res / 'usage_turns.csv'
    turns = list(csv.DictReader(open(f, encoding='utf8'))) if f.exists() else []
    w2 = w2_scores(p)
    out = []
    for arm in NAME:
        for rep in (1, 2, 3):
            d = res / f'{p.upper()}_L1_{arm}_rep{rep}'
            if not (d / 'meta.json').exists():
                continue
            meta = json.loads((d / 'meta.json').read_text())
            rounds = json.loads((d / 'rounds.json').read_text()) if (d / 'rounds.json').exists() else []
            post = json.loads((d / 'post.json').read_text()) if (d / 'post.json').exists() else {}
            mine = [t for t in turns if t['pipeline'] == d.name]

            def tot(k, who=None):
                return sum(float(t[k] or 0) for t in mine if who is None or t['agent'] == who)
            ho, jh = post.get('heldout') or {}, post.get('joint_heldout') or {}
            out.append({
                'problem': S.LABEL[p], 'internal': p, 'run': d.name, 'arm': arm, 'rep': rep,
                'status': meta.get('status'), 'rounds': len(rounds),
                # time = the sum of the rounds' durations (the same for every run; the runs resumed after the
                # network outage of 2026-12-11/12 would otherwise count the outage, and a resume restarts meta)
                'minutes': round(sum(r['t_end'] - r['t_start'] - outage(r) for r in rounds) / 60, 1),
                'cost_usd': round(tot('cost_usd'), 4), 'cost_collector': round(tot('cost_usd', 'collector'), 4),
                'cost_builder': round(tot('cost_usd', 'builder'), 4),
                'cost_reviewer': round(tot('cost_usd', 'reviewer'), 4), 'cost_fixer': round(tot('cost_usd', 'fixer'), 4),
                'input_tokens': int(tot('input_tokens')), 'output_tokens': int(tot('output_tokens')),
                'cache_read_tokens': int(tot('cache_read_tokens')), 'cache_write_tokens': int(tot('cache_write_tokens')),
                'total_tokens': int(tot('input_tokens') + tot('output_tokens') + tot('cache_read_tokens')
                                    + tot('cache_write_tokens')),
                'checker_minutes': round(sum(r.get('checker_seconds', 0) for r in rounds) / 60, 1),
                'heldout_rejected_of_12': ho.get('rejections'), 'heldout_mismatch_steps': ho.get('mismatch_steps'),
                'heldout_streams_rejected': ho.get('input_streams_rejected'),
                'joint_rejected': jh.get('n_rejected'), 'joint_configs': len(jh.get('rows', [])) or None,
                'w2_truth': round(w2[f'{arm}_rep{rep}']['mean'], 4) if f'{arm}_rep{rep}' in w2 else None,
                # relative to the noise floor (the true model against itself): comparable across problems
                'w2_rel': round(w2[f'{arm}_rep{rep}']['mean'] / w2['TRUTH']['mean'], 3) if f'{arm}_rep{rep}' in w2 else None,
                'w2_log': float(np.log(w2[f'{arm}_rep{rep}']['mean'] / w2['TRUTH']['mean'])) if f'{arm}_rep{rep}' in w2 else None,
            })
    return out


def first_row(p):
    res = PROJECT / 'results' / f'agent_runs_{p}' / f'{p.upper()}_L1_shared_rep0'
    post = json.loads((res / 'post.json').read_text()) if (res / 'post.json').exists() else {}
    ho, jh = post.get('heldout') or {}, post.get('joint_heldout') or {}
    w2 = w2_scores(p)
    f = PROJECT / 'results' / f'agent_runs_{p}' / 'usage_turns.csv'
    turns = [t for t in csv.DictReader(open(f, encoding='utf8')) if t['pipeline'] == res.name] if f.exists() else []
    return {'rejected': ho.get('rejections'), 'mismatch': ho.get('mismatch_steps'),
            'streams': ho.get('input_streams_rejected'), 'joint': jh.get('n_rejected'),
            'joint_n': len(jh.get('rows', [])),
            'w2': round(w2['first']['mean'], 4) if 'first' in w2 else None,
            'floor': round(w2['TRUTH']['mean'], 4) if 'TRUTH' in w2 else None,
            'kept': f"{w2.get('kept')}/{w2.get('periods')}",
            'cost': round(sum(float(t['cost_usd'] or 0) for t in turns), 4)}


def mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else float('nan')


def by_arm(rows):
    md = ('| Approach | Runs | Median cost ($) | Median time (min) | Median total tokens (M) | Median output tokens (k) | '
          'Median rounds | Mean held-out tests rejected (of 12) | Mean joint configurations rejected | Runs with exact '
          'held-out logic | Median distance to true model (× noise floor) |\n|---|---|---|---|---|---|---|---|---|---|---|\n')
    for arm in NAME:
        a = [r for r in rows if r['arm'] == arm]
        if not a:
            continue
        mis = [r['heldout_mismatch_steps'] for r in a if r['heldout_mismatch_steps'] is not None]
        jr = [f"{r['joint_rejected']}/{r['joint_configs']}" for r in a if r['joint_rejected'] is not None]
        md += (f"| {NAME[arm]} | {len(a)} | {S.med([r['cost_usd'] for r in a]):.3f} | "
               f"{S.med([r['minutes'] for r in a]):.1f} | {S.med([r['total_tokens'] for r in a]) / 1e6:.2f} | "
               f"{S.med([r['output_tokens'] for r in a]) / 1e3:.0f} | {S.med([r['rounds'] for r in a]):g} | "
               f"{mean([r['heldout_rejected_of_12'] for r in a]):.2f} | "
               f"{mean([r['joint_rejected'] for r in a]):.2f} ({', '.join(jr)}) | "
               f"{sum(x == 0 for x in mis)} of {len(mis)} | {S.med([r['w2_rel'] for r in a if r['w2_rel'] is not None]):.2f} |\n")
    return md


def table(rows, first):
    md = ('| Run | Rounds | Ended | Cost ($) | Time (min) | Total tokens (M) | Output tokens (k) | Held-out tests '
          'rejected (of 12) | Joint configurations rejected | Held-out logic mismatch steps | Input streams rejected | '
          'Distance to true model (W2; × noise floor) |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n')
    md += (f"| shared first model (round 1 of every run) | – | – | {first['cost']:.3f} | – | – | – | {first['rejected']} | "
           f"{first['joint']}/{first['joint_n']} | {first['mismatch']} | {first['streams']} | {first['w2']} |\n")
    for r in rows:
        md += (f"| {r['run']} | {r['rounds']} | {r['status']} | {r['cost_usd']:.3f} | {r['minutes']} | "
               f"{r['total_tokens'] / 1e6:.2f} | {r['output_tokens'] / 1e3:.0f} | {r['heldout_rejected_of_12']} | "
               f"{r['joint_rejected']}/{r['joint_configs']} | {r['heldout_mismatch_steps']} | "
               f"{r['heldout_streams_rejected']} | {r['w2_truth']} ({r['w2_rel']}×) |\n")
    md += (f"\nDistance to the true model: mean over the held-out periods kept ({first['kept']}; a period is skipped "
           f"when an output of the true model is undefined), R = 100 draws per period. Noise floor (true model "
           f"against itself): {first['floor']}.\n")
    return md


def perm_test(rows, key, n=20000, seed=0, pair=PAIRS[0]):
    """Two-sided permutation test of the difference in means (pair[0] − pair[1]), labels permuted within each
    problem. The rank of the distance is computed among the runs of the two arms only."""
    rng = np.random.default_rng(seed)
    rows = [dict(r) for r in rows if r['arm'] in pair]
    if key == 'w2_rank':
        for p in {r['internal'] for r in rows}:
            rr = sorted((r for r in rows if r['internal'] == p and r['w2_rel'] is not None), key=lambda r: r['w2_rel'])
            for i, r in enumerate(rr, 1):
                r['w2_rank'] = i
    data = [(r['internal'], r['arm'], r[key]) for r in rows if r.get(key) is not None]
    if not data:
        return None
    probs = sorted({d[0] for d in data})
    groups = {p: [(a, v) for q, a, v in data if q == p] for p in probs}

    def diff(lab):
        a = [v for p in probs for (_, v), l in zip(groups[p], lab[p]) if l == pair[0]]
        b = [v for p in probs for (_, v), l in zip(groups[p], lab[p]) if l == pair[1]]
        return (np.mean(a) - np.mean(b)) if a and b else 0.0
    obs = diff({p: [a for a, _ in groups[p]] for p in probs})
    cnt = 0
    for _ in range(n):
        lab = {p: list(rng.permutation([a for a, _ in groups[p]])) for p in probs}
        cnt += abs(diff(lab)) >= abs(obs) - 1e-12
    return obs, (cnt + 1) / (n + 1)


def joint_figure(rows, firsts):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ypos = {p: 5 - i for i, p in enumerate(PROBS)}
    for p in PROBS:
        n = firsts[p]['joint_n'] or 1
        ax.scatter(100 * firsts[p]['joint'] / n, ypos[p], marker='|', s=300, color='#999999', zorder=2)
        for k, arm in enumerate(NAME):
            vals = [100 * r['joint_rejected'] / r['joint_configs'] for r in rows
                    if r['internal'] == p and r['arm'] == arm and r['joint_rejected'] is not None]
            y = ypos[p] + (0.12 if k == 0 else -0.12)
            for i, v in enumerate(vals):
                ax.scatter(v, y + (i - 1) * 0.04, s=16, color=COL[arm], alpha=.5, linewidth=0)
            if vals:
                ax.scatter(np.mean(vals), y, s=90, color=COL[arm], edgecolor='white', linewidth=1.5, zorder=3)
    ax.set_yticks(list(ypos.values()), [SYS[p] for p in PROBS])
    ax.set_xlim(-5, 105)
    ax.set_xlabel('Held-out joint test: configurations rejected (%)')
    ax.grid(axis='x', color=S.GRID)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    h = [plt.Line2D([], [], color=COL[a], marker='o', ls='', ms=9, label=NAME[a]) for a in NAME]
    h += [plt.Line2D([], [], color='#999999', marker='|', ls='', ms=14, label='shared first model')]
    ax.legend(handles=h, frameon=False, loc='upper center', bbox_to_anchor=(0.5, 1.16), ncol=3, fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / 'figures' / 'F7_joint.png', dpi=150, bbox_inches='tight')
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'figures').mkdir(exist_ok=True)
    rows = [r for p in PROBS for r in rows_for(p)]
    for p in PROBS:                 # rank of the distance among the six runs of the problem (1 = closest)
        rr = sorted((r for r in rows if r['internal'] == p and r['w2_rel'] is not None), key=lambda r: r['w2_rel'])
        for i, r in enumerate(rr, 1):
            r['w2_rank'] = i
    for r in rows:
        r.setdefault('w2_rank', None)
    firsts = {p: first_row(p) for p in PROBS}
    with open(OUT / 'results.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    shared_cost = sum(v['cost'] for v in firsts.values())
    md = ('# Comparison: our procedure (validation as feedback, with the logic fixer) against LLM review (logs, outputs and '
           'code)\n\n' +
          'Setup: experiments/method_p10_12/README.md. Four errors per problem; every run starts from the '
          'problem\'s shared first model. Held-out = days 16–30. Costs are per run and exclude the shared first '
          f'model (one collector and one builder turn per problem, ${shared_cost:.3f} for all five).\n\n')
    md += '## Pooled over the five problems\n\n' + by_arm(rows) + '\n'
    st, stj = '', {}
    for pair in PAIRS:
      st += (f'# Permutation tests ({NAME[pair[0]]} − {NAME[pair[1]]}, labels permuted within problem, 20,000 draws)'
             '\n\n| Measure | Difference in means | p |\n|---|---|---|\n')
      for key, lab in (('heldout_rejected_of_12', 'held-out tests rejected (of 12)'),
                     ('joint_rejected', 'joint configurations rejected'),
                     ('heldout_mismatch_steps', 'held-out logic mismatch steps'),
                     ('w2_rank', 'rank of the distance to the true model among the six runs of the two arms (1-6)'),
                     ('w2_log', 'log distance to the true model (log of W2 / noise floor)'), ('cost_usd', 'cost ($)'), ('minutes', 'time (min)'),
                     ('total_tokens', 'total tokens')):
        r = perm_test(rows, key, pair=pair)
        if r:
            st += f'| {lab} | {r[0]:.3f} | {r[1]:.4f} |\n'
            stj.setdefault(f'{pair[0]}-{pair[1]}', {})[key] = {'diff': float(r[0]), 'p': float(r[1])}
      st += '\n'
    (OUT / 'stats.md').write_text(st, encoding='utf8')
    (OUT / 'stats.json').write_text(json.dumps(stj, indent=1))
    md += st.replace('# Permutation', '## Permutation')
    for p in PROBS:
        rr = [r for r in rows if r['internal'] == p]
        if rr:
            md += f'## {SYS[p]}\n\n' + by_arm(rr) + '\n' + table(rr, firsts[p]) + '\n'
    (OUT / 'results.md').write_text(md, encoding='utf8')
    S.figures(rows)
    S.aggregate_figures(rows)
    joint_figure(rows, firsts)
    print(md)


if __name__ == '__main__':
    main()
