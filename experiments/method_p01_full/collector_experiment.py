"""Agent experiment with three agents (collector, builder, test) on P01.

Each pipeline has a collector and a builder, each an isolated headless `claude -p` process in its own folder:
  C:/TwinAutoRuns/P01C_<arm>_rep<k>/collector   reads documents/ and from_test/, writes the builder's
                                                System description
  C:/TwinAutoRuns/P01C_<arm>_rep<k>/builder     builds exactly what is described
The test (this script, with the engine in C:/TwinAutoRuns/P01F_test) scores every round with both stages and
delivers a report to the collector:
  output : Part 2 only (subtrace-conditional)
  replay : Part 1 (step replay) + Part 2
The decision maker's documents state the Server 2 threshold as 5 (true 3). The decision maker is not
available during the run; a standing note in documents/ tells the collector to follow clear evidence.

One round: collector (prepare round k) -> builder (build) -> test -> report to the collector.
Stops at a pass (no step-replay mismatch, no Holm rejection) or after MAX_ROUNDS rounds.

Usage (from the TwinAuto folder):
  python -I experiments/method_p01_full/collector_experiment.py setup --reps 3
  python -I experiments/method_p01_full/collector_experiment.py run --arm replay --rep 1
  python -I experiments/method_p01_full/collector_experiment.py heldout --arm replay --rep 1
"""
import argparse
import importlib.util
import json
import os
import pickle
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
RUNS = Path('C:/TwinAutoRuns')
TEST = RUNS / 'P01F_test'
OUT = PROJECT / 'results' / 'agent_runs_p01c'
MAX_ROUNDS = 5


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AE = _load('agent_experiment', HERE / 'agent_experiment.py')        # score, deliverable, ensemble_crps
MW = _load('make_workspace', HERE / 'make_workspace.py')            # instructions, make_collector
ia = AE.ia

NOTE = """# Note from the decision maker

I am not available to answer questions while you work on this model. What I wrote in `user_prompt.md` is my best knowledge of how the help desk works, but parts of it may be out of date.

- Where the documents are silent, choose what the data support and say so in your log.
- If the data or a validation report clearly contradict what I wrote, follow the evidence. Record the decision in `conversation.md` as taken under this note, with the evidence.
- Do not wait for my answers: write the description and finish your round.
"""
COLLECTOR_FIRST = ('Read CLAUDE.md and prepare round 1. The decision maker is not available in this session: '
                   'read documents/decision_maker_note.md for their standing instructions.')
COLLECTOR_NEXT = ('The round {j} validation report is in from_test/round{j}.md. Prepare round {k}. The decision '
                  'maker is still not available: follow documents/decision_maker_note.md.')
BUILDER_FIRST = 'Read CLAUDE.md and build.'
BUILDER_NEXT = ('The collector may have changed the System description. Read CLAUDE.md again from disk and rebuild '
                'the model as needed. End your message with READY FOR REVIEW and list the files you read.')


def root(arm, rep):
    return RUNS / f'P01C_{arm}_rep{rep}'


def out_dir(arm, rep):
    d = OUT / f'P01C_{arm}_rep{rep}'
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(arm, rep, msg):
    line = f'{time.strftime("%H:%M:%S")} {msg}'
    with open(out_dir(arm, rep) / 'loop.log', 'a', encoding='utf8') as f:
        f.write(line + '\n')
    print(f'[{arm} {rep}] {line}', flush=True)


def setup(reps):
    sys.path.insert(0, str(HERE))
    from export import export_data
    with open(PROJECT / 'problems' / 'P01_helpdesk' / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    for arm in ('output', 'replay'):
        for rep in range(1, reps + 1):
            r = root(arm, rep)
            if r.exists():
                raise SystemExit(f'{r} exists')
            for d in ('sim', 'tmp'):
                (r / 'builder' / d).mkdir(parents=True)
            export_data(data['repair'], r / 'builder' / 'data', events=True)
            MW.make_collector(r, data, export_data)
            (r / 'collector' / 'documents' / 'decision_maker_note.md').write_text(NOTE, encoding='utf8')
            for path, text in MW.instructions(r).items():
                if path.parent.name in ('builder', 'collector'):
                    path.write_text(text, encoding='utf8')
    print('pipelines ready in', RUNS)


def agent(arm, rep, who, k, message):
    """One turn of the collector or the builder, resuming its own session."""
    cwd = root(arm, rep) / who
    sid = out_dir(arm, rep) / f'{who}_session.txt'
    cmd = [ia.CLAUDE, '-p', message]
    if sid.exists():
        cmd += ['--resume', sid.read_text().strip()]
    cmd += ia.FLAGS + ['--model', 'claude-opus-5-5']
    if who == 'collector':
        cmd += ['--add-dir', str(root(arm, rep) / 'builder')]   # it may edit builder/CLAUDE.md (its rules say only that)
    env = {v: os.environ[v] for v in ia.KEEP_ENV if v in os.environ}
    trans = out_dir(arm, rep) / f'{who}_transcript_round{k}.jsonl'
    t0 = time.time()
    with open(trans, 'w', encoding='utf8') as f:
        subprocess.run(cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT, text=True, encoding='utf8')
    final = None
    for line in trans.read_text(encoding='utf8').splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get('type') == 'result':
            final = d
    if final is None:
        raise RuntimeError(f'no result from {who}; see {trans}')
    if not sid.exists():
        sid.write_text(final['session_id'])
    (out_dir(arm, rep) / f'{who}_reply_round{k}.md').write_text(final.get('result') or '', encoding='utf8')
    usage = final.get('usage') or {}
    return {'seconds': round(time.time() - t0, 1), 'cost_usd': final.get('total_cost_usd'),
            'turns': final.get('num_turns'), 'output_tokens': usage.get('output_tokens'),
            'is_error': final.get('is_error')}


def run(arm, rep):
    state_f = out_dir(arm, rep) / 'rounds.json'
    rounds = json.loads(state_f.read_text()) if state_f.exists() else []
    k = len(rounds) + 1
    while k <= MAX_ROUNDS:
        rec = {'round': k}
        try:
            log(arm, rep, f'round {k}: collector starts')
            rec['collector'] = agent(arm, rep, 'collector', k,
                                     COLLECTOR_FIRST if k == 1 else COLLECTOR_NEXT.format(j=k - 1, k=k))
            shutil.copy(root(arm, rep) / 'builder' / 'CLAUDE.md', out_dir(arm, rep) / f'builder_CLAUDE_round{k}.md')
            log(arm, rep, f'round {k}: builder starts')
            rec['builder'] = agent(arm, rep, 'builder', k, BUILDER_FIRST if k == 1 else BUILDER_NEXT)
        except Exception as e:
            log(arm, rep, f'round {k}: agent failed: {e}')
            break
        snap = out_dir(arm, rep) / f'round{k}'
        if (snap / 'sim').exists():
            shutil.rmtree(snap / 'sim')
        shutil.copytree(root(arm, rep) / 'builder' / 'sim', snap / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
        try:
            md, s = AE.score(f'C_{arm}', rep, k, snap)
        except Exception as e:
            md, s = (f'## Validation results (round{k})\n\nThe test could not run the simulator:\n\n```\n{e}\n```\n',
                     {'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-1000:]})
        md = md.replace(f'P01F_C_{arm}_rep{rep}_round{k}', f'round{k}')
        (root(arm, rep) / 'collector' / 'from_test' / f'round{k}.md').write_text(AE.deliverable(md, arm),
                                                                                encoding='utf8')
        rec['score'] = s
        rounds.append(rec)
        state_f.write_text(json.dumps(rounds, indent=1))
        log(arm, rep, f'round {k}: mismatch steps {s.get("mismatch_steps")}, rejections {s.get("rejections")}, '
                      f'passed {s["passed"]}  (collector ${rec["collector"]["cost_usd"]:.2f}, '
                      f'builder ${rec["builder"]["cost_usd"]:.2f})')
        if s['passed']:
            break
        k += 1
    log(arm, rep, 'loop finished')


def heldout(arm, rep):
    rounds = json.loads((out_dir(arm, rep) / 'rounds.json').read_text())
    k = rounds[-1]['round']
    snap = out_dir(arm, rep) / f'round{k}'
    md, s = AE.score(f'C_{arm}', rep, k, snap, split='certify')
    with open(TEST / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    c = AE.ensemble_crps(snap, data['certify'])
    cref = AE.ensemble_crps(PROJECT / 'extension' / 'p01_runs' / 'correct', data['certify'])
    tag = f'P01F_C_{arm}_rep{rep}_round{k}_heldout'
    rows = json.loads((TEST / 'reports' / tag / 'report.json').read_text(encoding='utf8'))['subtrace']['rows']
    out = {'final_round': k, 'heldout': s, 'crps': c, 'crps_true': cref,
           'crps_ratio': [x / y for x, y in zip(c, cref)], 'max_W_ratio': max(r['W'] / r['null_q95'] for r in rows)}
    (out_dir(arm, rep) / 'heldout.json').write_text(json.dumps(out, indent=1))
    print(arm, rep, json.dumps(out))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['setup', 'run', 'heldout'])
    ap.add_argument('--arm', choices=['output', 'replay'])
    ap.add_argument('--rep', type=int)
    ap.add_argument('--reps', type=int, default=3)
    a = ap.parse_args()
    {'setup': lambda: setup(a.reps), 'run': lambda: run(a.arm, a.rep), 'heldout': lambda: heldout(a.arm, a.rep)}[a.cmd]()
