"""Agent experiment on P01 (figures F7, F8, F11): does step-replay feedback help builder agents repair?

Two arms, same builder instructions, same data; only the delivered report differs:
  output : Part 2 only (subtrace-conditional W, p-values, importance)
  replay : Part 1 (step replay) + Part 2
The builder starts from the System description with the Server 2 threshold at 5 (true 3) and is allowed
to correct a stated rule when the validation feedback contradicts it. It may not reconstruct the logic
from the event log.

Every round, whatever the arm, the snapshot is scored on days 1-15 with both parts (hidden from the
output arm). An agent passes when step replay finds no mismatch and no subtrace test is rejected (Holm).
The loop stops at a pass or after MAX_ROUNDS rounds. At the end the final simulator is evaluated on the
held-out days 16-30: subtrace tests, step replay and CRPS relative to the true model.

Agent folders live outside the project: C:/TwinAutoRuns/P01F_<arm>_rep<k>/.
Each agent runs as an isolated headless `claude -p` (no MCP, no web, no subagents, clean environment).

Usage (from the TwinAuto folder):
  python -I experiments/method_p01_full/agent_experiment.py setup --reps 5
  python -I experiments/method_p01_full/agent_experiment.py run --arm replay --rep 1
  python -I experiments/method_p01_full/agent_experiment.py heldout --arm replay --rep 1
"""
import argparse
import json
import os
import pickle
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
RUNS = Path('C:/TwinAutoRuns')
TEST = RUNS / 'P01F_test'
OUT = PROJECT / 'results' / 'agent_runs_p01f'
MAX_ROUNDS = 5
R_TEST = 50
PY = [sys.executable, '-I']

sys.path.insert(0, str(PROJECT / 'engine'))
import isolated_agent as ia  # noqa: E402  (CLAUDE path, KEEP_ENV, FLAGS)

FIRST = 'Read CLAUDE.md and build.'
NEXT = ('The round {k} validation report is in feedback/round{k}.md. Read it. Then read CLAUDE.md again from '
        'disk and rebuild the model as needed. End your message with READY FOR REVIEW (or FINAL) and list the '
        'files you read.')

OLD_RULES = [
    ("- The **System description is authoritative**. It tells you what to build: the logic and, under *Input "
     "models*, the distribution family to use for each stochastic component. Implement the logic exactly as "
     "written (capacity, queue discipline, server rules, thresholds), and use exactly the distribution families "
     "it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution "
     "families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.",
     "- The **System description is your starting point**. It tells you what to build: the logic and, under "
     "*Input models*, the distribution family to use for each stochastic component. Implement it as written in "
     "your first version. It may contain errors. **If the validation feedback in `feedback/` shows that a stated "
     "rule or input model disagrees with the real system, you may correct it.** In your report, say which rule "
     "you changed, from what to what, and which lines of the feedback led you to it. Do not change rules that "
     "the feedback gives no reason to change."),
    ("- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not "
     "use the event log to check or reconstruct the logic (queue lengths, server start rules, balking rules).",
     "- Use the data only to estimate the parameters of the input models. Do not use the event log to check or "
     "reconstruct the logic (queue lengths, server start rules, balking rules): corrections to the logic must be "
     "based on the validation feedback."),
    ("The System description is authoritative. If the feedback points to a rule that the System description "
     "states, report it; do not change that rule yourself.",
     "If the feedback points to a rule that the System description states, you may correct that rule, as "
     "described under *Rules*."),
]


def folder(arm, rep):
    return RUNS / f'P01F_{arm}_rep{rep}'


def out_dir(arm, rep):
    d = OUT / f'P01F_{arm}_rep{rep}'
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(arm, rep, msg):
    line = f'{time.strftime("%H:%M:%S")} {msg}'
    with open(out_dir(arm, rep) / 'loop.log', 'a', encoding='utf8') as f:
        f.write(line + '\n')
    print(f'[{arm} {rep}] {line}', flush=True)


# ---------------------------------------------------------------- setup

def setup(reps):
    sys.path.insert(0, str(HERE))
    from export import export_data
    with open(PROJECT / 'problems' / 'P01_helpdesk' / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    template = (HERE / 'builder_CLAUDE_agent_experiment.md').read_text(encoding='utf8')
    for old, new in OLD_RULES:
        assert old in template, old[:60]
        template = template.replace(old, new)
    for arm in ('output', 'replay'):
        for rep in range(1, reps + 1):
            f = folder(arm, rep)
            if f.exists():
                raise SystemExit(f'{f} exists')
            for d in ('sim', 'tmp', 'feedback'):
                (f / d).mkdir(parents=True)
            export_data(data['repair'], f / 'data', events=True)
            (f / 'CLAUDE.md').write_text(template.replace('{folder}', str(f)), encoding='utf8')
    if not TEST.exists():
        shutil.copytree(PROJECT / 'runs' / 'P01_full' / 'test', TEST,
                        ignore=shutil.ignore_patterns('reports', 'submissions', 'tmp', '__pycache__'))
        for d in ('reports', 'submissions', 'tmp'):
            (TEST / d).mkdir()
        shutil.copy(HERE / 'token_replay.py', TEST / 'engine' / 'token_replay.py')
    print('agent folders and test copy ready in', RUNS)


# ---------------------------------------------------------------- one agent round

def agent_round(arm, rep, k, message):
    cmd = [ia.CLAUDE, '-p', message]
    sid = out_dir(arm, rep) / 'session_id.txt'
    if k > 1:
        cmd += ['--resume', sid.read_text().strip()]
    cmd += ia.FLAGS + ['--model', 'claude-opus-5-5']
    env = {v: os.environ[v] for v in ia.KEEP_ENV if v in os.environ}
    trans = out_dir(arm, rep) / f'transcript_round{k}.jsonl'
    t0 = time.time()
    with open(trans, 'w', encoding='utf8') as f:
        subprocess.run(cmd, cwd=folder(arm, rep), env=env, stdout=f, stderr=subprocess.STDOUT, text=True,
                       encoding='utf8')
    final = None
    for line in trans.read_text(encoding='utf8').splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get('type') == 'result':
            final = d
    if final is None:
        raise RuntimeError(f'no result from agent; see {trans}')
    if k == 1:
        sid.write_text(final['session_id'])
    (out_dir(arm, rep) / f'reply_round{k}.md').write_text(final.get('result') or '', encoding='utf8')
    usage = final.get('usage') or {}
    return {'seconds': round(time.time() - t0, 1), 'cost_usd': final.get('total_cost_usd'),
            'turns': final.get('num_turns'), 'input_tokens': usage.get('input_tokens'),
            'output_tokens': usage.get('output_tokens'),
            'cache_read_tokens': usage.get('cache_read_input_tokens'),
            'cache_creation_tokens': usage.get('cache_creation_input_tokens'), 'is_error': final.get('is_error')}


def snapshot(arm, rep, k):
    dst = out_dir(arm, rep) / f'round{k}' / 'sim'
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(folder(arm, rep) / 'sim', dst, ignore=shutil.ignore_patterns('__pycache__'))
    return dst.parent


def score(arm, rep, k, snap, split='repair'):
    """Both parts on `split`; returns the report text and the pass flag."""
    tag = f'P01F_{arm}_rep{rep}_round{k}' + ('' if split == 'repair' else '')
    args = PY + ['run_test.py', '--tag', tag, '--model', str(snap), '--R', str(R_TEST), '--B', '50',
                 '--overwrite', '--split', split]
    p = subprocess.run(args, cwd=TEST, capture_output=True, text=True, encoding='utf8')
    rep_dir = TEST / 'reports' / (tag if split == 'repair' else tag + '_heldout')
    if not (rep_dir / 'report.json').exists():
        raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])
    res = json.loads((rep_dir / 'report.json').read_text(encoding='utf8'))
    md = (rep_dir / 'report.md').read_text(encoding='utf8')
    rp = res.get('replay')
    st = res.get('subtrace')
    mism = rp['n_mismatch_steps'] if rp else None
    rej = sum(r['p_holm'] < 0.05 for r in st['rows']) if st else None
    passed = rp is not None and st is not None and mism == 0 and rej == 0
    return md, {'mismatch_steps': mism, 'rejections': rej, 'passed': passed,
                'replay_counts': {c: v[1] for c, v in rp['counts'].items()} if rp else None,
                'replay_error': res.get('replay_error', '')[-500:], 'subtrace_error': res.get('subtrace_error', '')[-500:]}


def deliverable(md, arm):
    """The output arm sees Part 2 only. The header names only the round, not the arm."""
    import re
    md = re.sub(r'^## Validation results \(P01F_\w+?_round(\d+)\)', r'## Validation results (round\1)', md)
    if arm == 'replay':
        return md
    head, _, rest = md.partition('### Part 1.')
    part2 = rest[rest.find('### Part 2.'):] if '### Part 2.' in rest else rest
    return head + part2


def run(arm, rep):
    state_f = out_dir(arm, rep) / 'rounds.json'
    rounds = json.loads(state_f.read_text()) if state_f.exists() else []
    k = len(rounds) + 1
    while k <= MAX_ROUNDS:
        msg = FIRST if k == 1 else NEXT.format(k=k - 1)
        log(arm, rep, f'round {k}: agent starts')
        try:
            a = agent_round(arm, rep, k, msg)
        except Exception as e:
            log(arm, rep, f'round {k}: agent failed: {e}')
            break
        log(arm, rep, f'round {k}: agent done in {a["seconds"]} s, ${a["cost_usd"]}')
        snap = snapshot(arm, rep, k)
        try:
            md, s = score(arm, rep, k, snap)
        except Exception as e:
            md, s = f'## Validation results (round{k})\n\nThe test could not run the simulator:\n\n```\n{e}\n```\n', \
                {'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-1000:]}
        (folder(arm, rep) / 'feedback' / f'round{k}.md').write_text(deliverable(md, arm), encoding='utf8')
        rounds.append({'round': k, 'agent': a, 'score': s})
        state_f.write_text(json.dumps(rounds, indent=1))
        log(arm, rep, f'round {k}: mismatch steps {s.get("mismatch_steps")}, rejections {s.get("rejections")}, '
                      f'passed {s["passed"]}')
        if s['passed']:
            break
        k += 1
    log(arm, rep, 'loop finished')


# ---------------------------------------------------------------- held-out evaluation

def crps(reps, y):
    """Mean CRPS over periods, empirical ensemble formula; NaN outputs skipped."""
    vals = []
    for t in range(len(y)):
        x = reps[t][~np.isnan(reps[t])]
        if np.isnan(y[t]) or len(x) == 0:
            continue
        vals.append(np.mean(np.abs(x - y[t])) - 0.5 * np.mean(np.abs(x[:, None] - x[None, :])))
    return float(np.mean(vals))


def ensemble_crps(sim_dir, records, R=100, seed=5):
    import importlib.util
    sys.path.insert(0, str(TEST))
    from engine import runner
    import types
    spec = importlib.util.spec_from_file_location(f'm{abs(hash(str(sim_dir)))}', Path(sim_dir) / 'sim' / 'simulator.py')
    mod = importlib.util.module_from_spec(spec)
    cwd = os.getcwd()
    os.chdir(sim_dir)
    try:
        spec.loader.exec_module(mod)
        cand = types.SimpleNamespace(simulate_period=lambda st, p, fx, m, rng: {
            'y': tuple(float('nan') if v is None else float(v) for v in mod.simulate_period(st, p, fx, rng)['y'])})
        out = runner.run_config(cand, records, (0, 0), R, None, np.random.default_rng(seed))
    finally:
        os.chdir(cwd)
    y = np.array([r['y'] for r in records], dtype=float)
    return [crps(out['reps'][:, :, k], y[:, k]) for k in range(2)]


def heldout(arm, rep):
    rounds = json.loads((out_dir(arm, rep) / 'rounds.json').read_text())
    k = rounds[-1]['round']
    snap = out_dir(arm, rep) / f'round{k}'
    md, s = score(arm, rep, k, snap, split='certify')
    with open(TEST / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    c = ensemble_crps(snap, data['certify'])
    ref = PROJECT / 'extension' / 'p01_runs' / 'correct'
    cref = ensemble_crps(ref, data['certify'])
    tag = f'P01F_{arm}_rep{rep}_round{k}_heldout'
    res = json.loads((TEST / 'reports' / tag / 'report.json').read_text(encoding='utf8'))
    rows = res['subtrace']['rows']
    w_ratio = max(r['W'] / r['null_q95'] for r in rows)
    out = {'final_round': k, 'heldout': s, 'crps': c, 'crps_true': cref,
           'crps_ratio': [a / b for a, b in zip(c, cref)], 'max_W_ratio': w_ratio}
    (out_dir(arm, rep) / 'heldout.json').write_text(json.dumps(out, indent=1))
    print(arm, rep, json.dumps(out))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['setup', 'run', 'heldout'])
    ap.add_argument('--arm', choices=['output', 'replay'])
    ap.add_argument('--rep', type=int)
    ap.add_argument('--reps', type=int, default=5)
    a = ap.parse_args()
    if a.cmd == 'setup':
        setup(a.reps)
    elif a.cmd == 'run':
        run(a.arm, a.rep)
    else:
        heldout(a.arm, a.rep)
