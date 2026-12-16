"""The comparison of our procedure with LLM review, on P1-P5 (p08b, p09u, p10, p11, p12; four errors each).

Every run starts from one shared first model per problem ('shared' pipeline: one collector and one builder round on
the four-error documents, prompts/case4.md; then the problem's calculation error is planted by hand, plant.py).

Arm 'twofix' (our procedure, validation as feedback). Each round the model is checked in two stages on days 1-15:
  stage 1, the step replay with the full state compared (run_test.py --parts replay --full-state); it passes when every
    part matches in at least 95% of the cases (one point more for every earlier stage-2 rejection that put the
    largest share on the logic, at most 99%; gate()) and no step errs. A start-or-wait (C1) or class-choice (C2) decision below
    95% gets a surrogate fitted by the harness (surrogate_fit.py), once timing and state bookkeeping pass; if no
    surrogate reaches 95% out of sample, the run stops;
  stage 2, only if stage 1 passes: the joint subtrace-conditional output test with tree attribution (joint_test.py).
  Who acts on the report (route): the logic fixer (fixer_CLAUDE.md; the model's code, the step replay as a tool,
  check_logic.py, and Bash) for stage 1 not passing and for a stage-2 rejection whose largest importance share is the
  logic; it also keeps the logic rules of the System description in line with the code. Otherwise the collector
  (collector_F.md) corrects the input model with the largest share, and the builder (builder_S_CLAUDE.md) changes only
  what the collector lists. A fixer round has no collector or builder turn. make_twofix.py writes the instructions.
Arm 'reviewc' (LLM review): the same collector rules and builder (collector_Bc.md, builder_CLAUDE.md), but the check is
  an LLM reviewer (reviewer_code_CLAUDE.md; Read, Grep, Glob, Write, no Bash) that sees the documents, the recorded
  event log and outputs, the event logs and outputs of 10 free runs of the current model, and a read-only copy of its
  code, and nothing from our test.
Both arms: the builder (and the fixer) start a fresh session every round; Haiku 5.5 for every agent. Handoff guard: a
collector that changed the System description but left its change list empty is asked to fill it in. A collector that
leaves the description unchanged while the report still flags a problem is asked once more; if it still changes
nothing, the round passes with the same model and report. A run ends when its own check is clean, on a stop, or after
MAX_ROUNDS rounds.

  python -I common/experiment.py shared --problem p10
  python -I common/experiment.py setup --problem p10 --arms twofix reviewc --reps 1 2 3
  python -I common/experiment.py run --problem p10 --arm twofix --rep 1
  python -I common/experiment.py post --problem p10 --arm twofix --rep 1
  python -I common/experiment.py usage --problem p10
(common/launch_compare.py runs the setup, the runs and post for all problems.)
"""
import argparse
import csv
import importlib.util
import json
import os
import pickle
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROJECT = ROOT.parent.parent
RUNS = Path('C:/TwinAutoRuns')
sys.path.insert(0, str(PROJECT / 'engine'))
import isolated_agent as ia  # noqa: E402

MODEL = 'claude-haiku-5-5'
THINKING = ['--thinking-display', 'summarized']
MAX_ROUNDS = 8
COST_CAP = 5.0              # per pipeline
TURN_TIMEOUT = 45 * 60
R_TEST = 20          # replications per period and configuration in our test (50 until 2026-12-06)
PY = [sys.executable, '-I']
ARMS = ('twofix', 'reviewc')
GUARD_TRIES = 2
STAGE_PASS = 0.95           # stage 1 passes when every part of the step replay matches this often
GATE_STEP, GATE_MAX = 0.01, 0.99   # 2026-12-15: every stage-2 rejection that blames the logic raises the stage-1
                                   # gate by one point, up to 99%; surrogates keep STAGE_PASS
RULE_KINDS = {'C1': 'c1', 'C2': 'c2'}   # replay components that a surrogate can replace
PROB = None                 # set in main()


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


FR = _load('free_runs', HERE / 'free_runs.py')
SYSTEMS = {'p08b': 'call centre', 'p09u': 'help desk', 'p10': 'repair shop', 'p11': 'clinic', 'p12': 'warehouse'}
NOTE = """# Note from the decision maker

I am not available to answer questions while you work on this model. What I wrote in `user_prompt.md` is my best knowledge of how the {system} works, but parts of it may be out of date.

- In round 1, write what `user_prompt.md` says: the logic and the distribution families.
- If a report clearly contradicts what I wrote, follow the evidence. Record the decision in `conversation.md` as taken under this note, with the evidence.
- Do not wait for my answers: write the description and finish your round.
"""
COLLECTOR_FIRST = ('Read CLAUDE.md and prepare round 1. The decision maker is not available in this session: '
                   'read documents/decision_maker_note.md for their standing instructions.')
COLLECTOR_SEEDED = ('Read CLAUDE.md. You wrote the round-1 System description in an earlier session: see '
                    'spec/round1.md, log.md and conversation.md. The round 1 report is in from_test/round1.md. Prepare '
                    'round 2. The decision maker is still not available: follow documents/decision_maker_note.md.')
COLLECTOR_SEEDED_LATE = ('Read CLAUDE.md. You wrote the round-1 System description in an earlier session: see '
                         'spec/round1.md, log.md and conversation.md. The reports so far are in from_test/; the newest '
                         'is round{j}.md. Prepare round {k}. The decision maker is still not available: follow '
                         'documents/decision_maker_note.md.')
COLLECTOR_NEXT = ('The round {j} report is in from_test/round{j}.md. Prepare round {k}. The decision '
                  'maker is still not available: follow documents/decision_maker_note.md.')
# a collector's "no change" does not end the run while the last report is not clean
NO_CHANGE_AGAIN = {
    'twofix': ('You left the System description unchanged, but the round {j} report still rejects the model. The run '
                 'ends only when no test rejects it (or at the round limit): an unchanged description gives the same '
                 'model and the same report. Read from_test/round{j}.md again, find what it points to in the model or '
                 'its description, and change the description (with its "Changes from the previous version" '
                 'subsection). The decision maker is still not available: follow documents/decision_maker_note.md.'),
    'reviewc': ('You left the System description unchanged, but the round {j} report still lists problems. The run '
                'ends only when the report lists none (or at the round limit): an unchanged description gives the same '
                'model and the same report. Read from_test/round{j}.md again, find what it points to in the model or '
                'its description, and change the description (with its "Changes from the previous version" '
                'subsection). The decision maker is still not available: follow documents/decision_maker_note.md.')}
NO_CHANGE_REPORT = {
    'twofix': ('**Round {k}: the description was not changed, so the model was not rebuilt or tested again. The round '
                 '{j} report below still stands.**\n\n'),
    'reviewc': ('**Round {k}: the description was not changed, so the model was not rebuilt or reviewed again. The round '
                '{j} report below still stands.**\n\n')}
FIXER_MSG = ('Read CLAUDE.md. The validation report on the current model is in report.md. Correct the logic in sim/ '
             'as CLAUDE.md says, and check it with check_logic.py.')
FIXER_S2 = ('**Stage 1 passes, but stage 2 rejects the model and puts the largest share of the distance on the logic '
            '({share:.0%}).** The logic still differs from the recorded events somewhere: the stage-1 mismatches that '
            'remain (even though every part is above the threshold) show where. Correct them. Run check_logic.py for '
            'every mismatching step. From the next check on, stage 1 passes only when every part matches in at least '
            '{gate:.0%} of the cases.\n\n')
BUILDER_FIRST = 'Read CLAUDE.md and build.'
BUILDER_NEXT = ('Read CLAUDE.md from disk and rebuild: change exactly what the subsection "Changes from the '
                'previous version" of the System description lists. End your message with READY FOR REVIEW '
                'and list the files you read.')
COLLECTOR_FIX = ('You changed the System description in the builder\'s CLAUDE.md, but its subsection "### Changes '
                 'from the previous version" {problem}. The builder changes only what that subsection lists, so as it '
                 'stands it will not apply your changes. Replace that subsection with one line per rule or input '
                 'model you changed, saying what it was and what it is now. Change nothing else.')
REVIEW_FIRST = ('Read CLAUDE.md and review round 1: the results of the round-1 model are in model_results/round1/. '
                'Write reports/round1.md.')
REVIEW_NEXT = ('The results of the round-{k} model are in model_results/round{k}/. Review it and write '
               'reports/round{k}.md.')


def reviewer_flags():
    """The reviewer reads only: no Bash (so it cannot run code), the same other restrictions as every agent."""
    f = [x for x in ia.FLAGS if x != 'Bash']
    i = f.index('--disallowedTools') + 1
    return f[:i] + ['Bash'] + f[i:]


def flags(arm, who):
    """The reviewer reads only (no Bash); every other agent has the standard tools."""
    return reviewer_flags() if who == 'reviewer' else ia.FLAGS


# ---------------------------------------------------------------- the System description in the builder's file

def description(text):
    """(body, change list) of the builder's System description; the change list is None if the subsection is
    missing."""
    m = re.search(r'^## System description\s*\n(.*?)(?=^## )', text, re.S | re.M)
    sec = m.group(1) if m else ''
    parts = re.split(r'^### Changes from the previous version[^\n]*\n', sec, maxsplit=1, flags=re.M)
    return parts[0].strip(), (parts[1].strip() if len(parts) > 1 else None)


def handoff(prev_text, cur_text):
    """'unchanged' (body unchanged), 'ok', or what is wrong with the change list when the body changed."""
    pb, _ = description(prev_text)
    cb, cl = description(cur_text)
    if pb == cb:
        return 'unchanged'
    if cl is None:
        return 'is missing'
    if not cl or cl.lower().startswith('none'):
        return 'says None'
    return 'ok'


def P():
    return _load('problem', ROOT / 'problems' / PROB / 'problem.py')


def test_dir():
    return RUNS / f'{PROB.upper()}_test'


def out_root():
    return PROJECT / 'results' / f'agent_runs_{PROB}'


def ledger():
    return out_root() / 'ledger.jsonl'


def pid(arm, rep):
    return f'{PROB.upper()}_L1_{arm}_rep{rep}'


def root(arm, rep):
    return RUNS / pid(arm, rep)


def out_dir(arm, rep):
    d = out_root() / pid(arm, rep)
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(key, msg):
    line = f'{time.strftime("%H:%M:%S")} {msg}'
    with open(out_dir(*key) / 'loop.log', 'a', encoding='utf8') as f:
        f.write(line + '\n')
    print(f'[{pid(*key)}] {line}', flush=True)


# ---------------------------------------------------------------- setup

def setup(reps, arms=ARMS):
    """Every run starts from the shared first model (with its planted calculation error)."""
    return setup_seeded(reps, arms)


def _folders(r, data, prompt):
    """The collector's and the builder's folders of one pipeline (as in setup)."""
    from export import export_data
    bd, co = r / 'builder', r / 'collector'
    for d in ('sim', 'tmp'):
        (bd / d).mkdir(parents=True)
    for d in ('documents', 'spec', 'from_test', 'tmp'):
        (co / d).mkdir(parents=True)
    export_data(data['repair'], bd / 'data', events=True)
    export_data(data['repair'], co / 'data', events=True)
    (co / 'documents' / 'user_prompt.md').write_text(prompt, encoding='utf8')
    (co / 'documents' / 'decision_maker_note.md').write_text(NOTE.format(system=SYSTEMS[PROB]), encoding='utf8')
    (co / 'log.md').write_text('# Collector log\n', encoding='utf8')
    (co / 'conversation.md').write_text('# Conversation with the decision maker\n', encoding='utf8')
    return bd, co


def section(text, name='System description'):
    m = re.search(rf'^## {name}\s*\n.*?(?=^## )', text, re.S | re.M)
    return m.group(0)


def shared():
    """The shared first model of the comparison of 2026-12-11: one collector round 1 (a copy of the four-error
    documents, prompts/case4.md) and one builder round 1. The problem's calculation error is planted afterwards, by
    hand (planted.json in the results folder), before setup_seeded."""
    sys.path.insert(0, str(HERE))
    key = ('shared', 0)
    r = root(*key)
    if r.exists():
        raise SystemExit(f'{r} exists')
    with open(test_dir() / 'data' / 'history.pkl', 'rb') as fh:
        data = pickle.load(fh)
    ag = ROOT / 'problems' / PROB / 'agents'
    bd, co = _folders(r, data, (ROOT / 'problems' / PROB / 'prompts' / 'case4.md').read_text(encoding='utf8'))
    (bd / 'CLAUDE.md').write_text((ag / 'builder_CLAUDE.md').read_text(encoding='utf8').replace('{folder}', str(bd)),
                                  encoding='utf8')
    (co / 'CLAUDE.md').write_text((ag / 'collector_B.md').read_text(encoding='utf8').replace('{folder}', str(co))
                                  .replace('{builder_claude}', str(bd / 'CLAUDE.md')), encoding='utf8')
    rec = {'round': 1, 't_start': time.time()}
    log(key, 'round 1: collector starts (shared first model)')
    rec['collector'] = agent(key, 'collector', 1, COLLECTOR_FIRST)
    shutil.copy(bd / 'CLAUDE.md', out_dir(*key) / 'builder_CLAUDE_round1.md')
    log(key, 'round 1: builder starts (shared first model)')
    rec['builder'] = agent(key, 'builder', 1, BUILDER_FIRST)
    shutil.copytree(bd / 'sim', out_dir(*key) / 'round1_as_built' / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
    rec['t_end'] = time.time()
    (out_dir(*key) / 'rounds.json').write_text(json.dumps([rec], indent=1))
    log(key, f'shared first model built; spent ${spent(pid(*key)):.2f}')


def setup_seeded(reps, arms):
    """Every run of the seeded arms starts from the shared first model (with its planted calculation error)."""
    src, so = root('shared', 0), out_dir('shared', 0)
    planted = json.loads((so / 'planted.json').read_text(encoding='utf8'))
    with open(test_dir() / 'data' / 'history.pkl', 'rb') as fh:
        data = pickle.load(fh)
    ag = ROOT / 'problems' / PROB / 'agents'
    desc = section((src / 'builder' / 'CLAUDE.md').read_text(encoding='utf8'))
    for arm in arms:
        for rep in reps:
            r = root(arm, rep)
            if r.exists():
                raise SystemExit(f'{r} exists')
            ign = shutil.ignore_patterns('__pycache__')
            shutil.copytree(src / 'builder', r / 'builder', ignore=ign)
            shutil.copytree(src / 'collector', r / 'collector', ignore=ign)
            bd, co = r / 'builder', r / 'collector'
            for g in list(co.rglob('*.md')):
                if g.parent.name != 'documents':
                    g.write_text(g.read_text(encoding='utf8').replace(str(src), str(r)), encoding='utf8')
            cfile = {'reviewc': 'collector_Bc.md', 'twofix': 'collector_F.md'}[arm]
            (co / 'CLAUDE.md').write_text((ag / cfile).read_text(encoding='utf8').replace('{folder}', str(co))
                                          .replace('{builder_claude}', str(bd / 'CLAUDE.md')), encoding='utf8')
            bname = 'builder_S_CLAUDE.md' if arm == 'twofix' else 'builder_CLAUDE.md'
            tmpl = (ag / bname).read_text(encoding='utf8').replace('{folder}', str(bd))
            btext = tmpl.replace(section(tmpl), desc.replace(str(src), str(r)))
            (bd / 'CLAUDE.md').write_text(btext, encoding='utf8')
            if arm == 'twofix':
                fx = r / 'fixer'
                for d in ('tmp', 'check'):
                    (fx / d).mkdir(parents=True)
                shutil.copytree(bd / 'data', fx / 'data')
                (fx / 'CLAUDE.md').write_text((ag / 'fixer_CLAUDE.md').read_text(encoding='utf8')
                                              .replace('{folder}', str(fx)), encoding='utf8')
                (fx / 'check_logic.py').write_text((HERE / 'fixer_tools' / 'check_logic.py').read_text(encoding='utf8')
                                                   .replace('@TEST@', str(test_dir()))
                                                   .replace('@TAG@', pid(arm, rep) + '_fixcheck'), encoding='utf8')
                (fx / 'log.md').write_text('# Logic fixer log\n', encoding='utf8')
            if arm == 'reviewc':
                v = r / 'reviewer'
                for d in ('model_results', 'reports', 'model'):
                    (v / d).mkdir(parents=True)
                shutil.copytree(co / 'documents', v / 'documents')
                FR.real_data(data['repair'], v / 'data', P())
                (v / 'CLAUDE.md').write_text((ag / 'reviewer_code_CLAUDE.md').read_text(encoding='utf8')
                                             .replace('{folder}', str(v)), encoding='utf8')
            od = out_dir(arm, rep)
            shutil.copy(bd / 'CLAUDE.md', od / 'builder_CLAUDE_round1.md')
            (od / 'seeded.json').write_text(json.dumps({'shared': str(src), 'planted': planted}, indent=1))
            if ledger().exists() and pid(arm, rep) in ledger().read_text(encoding='utf8'):
                with open(ledger(), 'a', encoding='utf8') as f:      # set up again: the cost cap starts from 0
                    f.write(json.dumps({'pipeline': pid(arm, rep), 'reset': time.strftime('%Y-%m-%d %H:%M')}) + '\n')
            for g in ('collector_session.txt', 'collector_total.txt'):
                assert not (od / g).exists()
            print('ready (seeded)', r)


# ---------------------------------------------------------------- agents

def spent(pipeline=None):
    """Cost in the ledger: of one pipeline since its last reset (a row {'pipeline': ..., 'reset': ...} written by
    setup when the pipeline is set up again), or of all rows."""
    if not ledger().exists():
        return 0.0
    rows = [json.loads(l) for l in ledger().read_text(encoding='utf8').splitlines() if l.strip()]
    if pipeline is None:
        return sum(r.get('cost', 0.0) for r in rows)
    total = 0.0
    for r in rows:
        if r['pipeline'] == pipeline:
            total = 0.0 if r.get('reset') else total + r['cost']
    return total


def last_result(path):
    final = None
    for line in path.read_text(encoding='utf8', errors='replace').splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(d, dict) and d.get('type') == 'result':
            final = d
    return final


def agent(key, who, k, message):
    """One turn of an agent. The builder starts a fresh session every round; the collector and the reviewer resume
    their own sessions. Returns time and the cost of this turn only."""
    out = out_dir(*key)
    cwd = root(*key) / who
    sid, tot = out / f'{who}_session.txt', out / f'{who}_total.txt'
    env = {v: os.environ[v] for v in ia.KEEP_ENV if v in os.environ}
    t0, attempts = time.time(), []
    fresh = who in ('builder', 'fixer')
    for attempt in range(1, 4):
        if spent(pid(*key)) >= COST_CAP:
            raise RuntimeError(f'cost cap of ${COST_CAP} reached')
        cmd = [ia.CLAUDE, '-p', message]
        if sid.exists() and not fresh:
            cmd += ['--resume', sid.read_text().strip()]
        cmd += flags(key[0], who) + ['--model', MODEL] + THINKING
        if who == 'collector':
            cmd += ['--add-dir', str(root(*key) / 'builder')]
        trans = out / (f'{who}_transcript_round{k}' + (f'_try{attempt}' if attempt > 1 else '') + '.jsonl')
        try:
            with open(trans, 'w', encoding='utf8') as f:
                subprocess.run(cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT, text=True, encoding='utf8',
                               stdin=subprocess.DEVNULL, timeout=TURN_TIMEOUT)
        except subprocess.TimeoutExpired:
            attempts.append('timeout')
        final = last_result(trans)
        if final is not None:
            total = final.get('total_cost_usd') or 0.0
            before = float(tot.read_text()) if tot.exists() else 0.0
            cost = total if fresh else (total - before if total >= before else total)
            tot.write_text(str(before + total if fresh else max(total, before)))
            with open(ledger(), 'a', encoding='utf8') as f:
                f.write(json.dumps({'pipeline': pid(*key), 'who': who, 'round': k, 'cost': cost}) + '\n')
            if not sid.exists() and final.get('session_id'):
                sid.write_text(final['session_id'])
            if not final.get('is_error'):
                (out / f'{who}_reply_round{k}.md').write_text(final.get('result') or '', encoding='utf8')
                u = final.get('usage') or {}
                return {'seconds': round(time.time() - t0, 1), 'cost_usd': cost, 'turns': final.get('num_turns'),
                        'output_tokens': u.get('output_tokens'), 'attempts': attempt,
                        'models': sorted((final.get('modelUsage') or {}))}
        attempts.append('error')
        time.sleep(30 * attempt)
    raise RuntimeError(f'{who} failed three times ({attempts}); see {trans}')


# ---------------------------------------------------------------- checkers

def score(arm, rep, k, snap, split='repair', inputs=True):
    """Our full test on a model folder (held-out scoring in post): the step replay with the full state, the
    one-dimensional subtrace-conditional tests and the input streams. Clean = no mismatch, no rejected test, no
    rejected stream."""
    tag = f'{pid(arm, rep)}_round{k}'
    args = PY + ['run_test.py', '--tag', tag, '--model', str(snap), '--R', str(R_TEST), '--B', '50',
                 '--overwrite', '--split', split] + (['--inputs'] if inputs else []) + \
        ['--full-state']
    p = subprocess.run(args, cwd=test_dir(), capture_output=True, text=True, encoding='utf8')
    rep_dir = test_dir() / 'reports' / (tag if split == 'repair' else tag + '_heldout')
    if not (rep_dir / 'report.json').exists():
        raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])
    res = json.loads((rep_dir / 'report.json').read_text(encoding='utf8'))
    md = (rep_dir / 'report.md').read_text(encoding='utf8')
    rp, st, inp = res.get('replay'), res.get('subtrace'), res.get('inputs')
    mism = rp['n_mismatch_steps'] if rp else None
    rej = sum(r['p_holm'] < 0.05 for r in st['rows']) if st else None
    irej = inp['n_rejected'] if inp else None
    passed = rp is not None and st is not None and (inp is not None or not inputs) and mism == 0 and rej == 0 \
        and not irej
    return md, {'mismatch_steps': mism, 'rejections': rej, 'input_streams_rejected': irej, 'passed': passed,
                'replay_counts': {c: v[1] for c, v in rp['counts'].items()} if rp else None,
                'errors': {x: res.get(x, '')[-600:] for x in ('replay_error', 'subtrace_error', 'inputs_error')
                           if res.get(x)}}


def deliverable(md, k):
    return re.sub(r'^## Validation results \([^)]*\)', f'## Validation results (round{k})', md)


STAGES = (('replay', 'Stage 1. Logic: step replay', '### Part 1. Logic: step replay'),
            ('joint', 'Stage 2. Input models in the whole model: joint output test',
             '### Stage 2. Input models in the whole model: joint output test'))


def joint_part(arm, rep, k, snap, split='repair', tag=None):
    """Stage 2 of the two-stage procedure (common/joint_test.py) on a model folder; (markdown, report.json)."""
    tag = tag or f'{pid(arm, rep)}_round{k}_s2'
    out = test_dir() / 'reports' / tag
    p = subprocess.run(PY + [str(HERE / 'joint_test.py'), PROB, str(snap), split, str(out), '3'],
                       capture_output=True, text=True, encoding='utf8', timeout=7200)
    if not (out / 'report.json').exists():
        raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])
    res = json.loads((out / 'report.json').read_text(encoding='utf8'))
    res['joint_seconds'] = res['seconds']
    return (out / 'report.md').read_text(encoding='utf8'), res


def run_part(arm, rep, k, snap, part):
    """One part of our test on the round-k model; (markdown of that part, report.json)."""
    if part == 'joint':
        return joint_part(arm, rep, k, snap)
    tag = f'{pid(arm, rep)}_round{k}_s{[x[0] for x in STAGES].index(part) + 1}'
    args = PY + ['run_test.py', '--tag', tag, '--model', str(snap), '--R', str(R_TEST), '--B', '50', '--overwrite',
                 '--parts', part, '--no-tables', '--full-state']
    p = subprocess.run(args, cwd=test_dir(), capture_output=True, text=True, encoding='utf8')
    rep_dir = test_dir() / 'reports' / tag
    if not (rep_dir / 'report.json').exists():
        raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])
    res = json.loads((rep_dir / 'report.json').read_text(encoding='utf8'))
    md = (rep_dir / 'report.md').read_text(encoding='utf8')
    i = md.find('### ')
    return (md[i:] if i >= 0 else md), res


def fit_surrogates(key, kinds):
    """The harness fits surrogates for the named decision kinds into the builder's surrogates/."""
    dest = root(*key) / 'builder' / 'surrogates'
    p = subprocess.run(PY + [str(HERE / 'surrogate_fit.py'), str(test_dir()), str(dest), ','.join(kinds),
                             str(STAGE_PASS)],
                       capture_output=True, text=True, encoding='utf8', timeout=3600)
    if p.returncode != 0:
        raise RuntimeError('surrogate fit failed: ' + p.stderr[-2000:])
    res = json.loads(p.stdout.strip().splitlines()[-1])
    if (dest / 'surrogate.json').exists():          # keep a copy of what the builder was given in this round
        shutil.copytree(dest, out_dir(*key) / f'surrogates_round{len(list(out_dir(*key).glob("surrogates_round*"))) + 1}',
                        ignore=shutil.ignore_patterns('__pycache__'))
    return res


def check_staged(key, k, snap, gate_=STAGE_PASS):
    """Stage 1 (step replay), then stage 2 (joint output test) only if stage 1 passes; surrogates for C1/C2 below
    the threshold once timing and state bookkeeping pass. gate_ is the pass rate of stage 1 (gate()); surrogates are
    fitted only for decisions below STAGE_PASS, so a decision between STAGE_PASS and a raised gate goes to the fixer."""
    arm, rep = key
    out = {'stages': {}, 'surrogates': {}, 'gate': gate_}
    logic_n = round((gate_ - STAGE_PASS) / GATE_STEP)
    md = f'## Validation results (round{k})\n\nData: days 1–15.\n\n'
    pr = P()
    names = {'C1': 'C1 start or wait', 'C2': f'C2 which {pr.JOB}', 'C3': 'C3 which server',
             'abandonment': getattr(pr, 'ABANDON_PLURAL', 'abandonments'), 'bookkeeping': 'state bookkeeping'}
    head = []
    body = ''
    stop = None
    passed_all = True
    stages = STAGES
    for n, (part, title, old) in enumerate(stages, 1):
        for attempt in range(3):           # 2026-12-11: a crash of the harness (e.g. out of memory) is run again
            try:
                text, res = run_part(arm, rep, k, snap, part)
                break
            except Exception as e:
                text, res = f'{old}\n\nThe test could not run:\n\n```\n{str(e)[-1500:]}\n```\n', {}
                log(key, f'round {k}: {part} crashed (attempt {attempt + 1}): {str(e)[-200:]}')
                time.sleep(60 * (attempt + 1))
        if not res:
            # a test that cannot run is not a report; the run stops (and can be resumed)
            raise RuntimeError(f'{part} crashed three times')
        text = text.replace(old, '### ' + title, 1).replace('even when Part 1 shows', 'even when stage 1 shows')
        st = {'seconds': res.get(f'{part}_seconds'), 'error': bool(res.get(f'{part}_error')) or not res}
        if part == 'replay':
            rp = res.get('replay')
            if rp:
                rates = {c: (1 - m / n_) if n_ else None for c, (n_, m) in rp['counts'].items()}
                low = [c for c, r in rates.items() if c != 'error' and r is not None and r < gate_]
                errs = rp['counts'].get('error', [0, 0])[1]
                st.update(counts=rp['counts'], match=rates, below=low, errors=errs,
                          passed=not low and not errs and not st['error'])
                text += ('\n**Match rates** (stage 1 passes when every part matches in at least '
                         f'{gate_:.0%} of the cases checked and no step ends in an error' +
                         (f'; the threshold is {gate_:.0%} because stage 2 has put the largest share on the logic '
                          f'{logic_n} time' + ('s' if logic_n > 1 else '') + f' (start {STAGE_PASS:.0%}, one point more '
                          f'each time, at most {GATE_MAX:.0%})' if gate_ > STAGE_PASS else '') + '): ' +
                         '; '.join(f'{names.get(c, c)} {r:.1%}' + (' (below)' if c in low else '')
                         for c, r in rates.items() if r is not None and c != 'error') +
                         (f'; steps with an error: **{errs}**' if errs else '') + '.\n')
                todo = [RULE_KINDS[c] for c in low if c in RULE_KINDS and rates[c] < STAGE_PASS]
                calc = [c for c in low if c in ('bookkeeping', 'timing')] + (['error'] if errs else [])
                if todo and calc:
                    # calculation first (as the procedure: r1 patches the calculation, r2 learns the surrogate): a wrong
                    # state makes the decisions after it look wrong, so no surrogate is fitted while it is wrong
                    st['surrogates_deferred'] = todo
                    todo = []
                    text += ('\n**No surrogate in this round.** ' +
                             ' and '.join(names.get(c, 'steps with an error') for c in calc) +
                             (' is' if len(calc) == 1 else ' are') + f' below {gate_:.0%} or in error. A wrong state '
                             'makes the decisions that follow it look wrong, so the state is corrected first; '
                             'surrogates for decisions still below the threshold are fitted once it passes.\n')
                if todo:
                    given = set(json.loads((root(*key) / 'builder' / 'surrogates' / 'surrogate.json')
                                           .read_text(encoding='utf8'))['models']) \
                        if (root(*key) / 'builder' / 'surrogates' / 'surrogate.json').exists() else set()
                    new = [x for x in todo if x not in given]
                    fit = fit_surrogates(key, new) if new else {}
                    out['surrogates'] = {'fitted': fit, 'already_given': sorted(set(todo) & given)}
                    text += '\n**Surrogate rules.**\n\n'
                    for x in todo:
                        what = 'start or wait' if x == 'c1' else 'which class'
                        if x in given:
                            text += (f'- `{x}` ({what}): the surrogate in the builder\'s `surrogates/` was already '
                                     'given in an earlier round; the decision still matches in fewer than '
                                     f'{STAGE_PASS:.0%} of the cases.\n')
                            continue
                        f = fit[x]
                        tries = ', '.join(f"{t['kind'] if t['kind'] != 'linear' else 'logistic regression'}"
                                          f"{'' if t['kind'] != 'tree' else ' (depth %d)' % t['depth']} "
                                          f"{t['accuracy']:.1%}" for t in f['tries'])
                        if f['kept']:
                            text += (f'- `{x}` ({what}): a surrogate is in the builder\'s `surrogates/`. On recorded '
                                     f'days not used to fit it, it agrees with {f["accuracy"]:.1%} of the real '
                                     f'decisions ({f["n"]} on all days' +
                                     (', counting each server that waited until the next event as one more decision'
                                      if x == 'c1' else '') + f'; models tried: {tries}).\n')
                        else:
                            text += (f'- `{x}` ({what}): no surrogate agrees with {STAGE_PASS:.0%} of the real '
                                     f'decisions on recorded days not used to fit it (models tried: {tries}).\n')
                            stop = f'R1 did not pass: no surrogate for {x} reaches {STAGE_PASS:.0%}'
            else:
                st['passed'] = False
        else:
            st.update(rejected=res.get('n_rejected'), passed=bool(res) and res.get('n_rejected') == 0,
                      importance=res.get('importance'))
        out['stages'][n] = st
        head.append(f'stage {n} ' + ('passes' if st['passed'] else 'does not pass'))
        body += text + '\n'
        if not st['passed']:
            passed_all = False
            break
    if len(head) < len(stages):
        head.append('the later stage was not checked' if len(stages) - len(head) == 1
                    else 'the later stages were not checked')
    md += 'Stages: ' + '; '.join(head) + '.\n\n' + body
    if stop:
        md += f'\n**The run stops here: {stop}.**\n'
    out['stop'] = stop
    out['stage_reached'] = len(out['stages'])
    return md, passed_all, {'score': out}


def check_review(key, k, snap):
    v = root(*key) / 'reviewer'
    if (v / 'model' / 'sim').exists():            # the reviewer's read-only copy of the current model
        shutil.rmtree(v / 'model' / 'sim')
    shutil.copytree(snap / 'sim', v / 'model' / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
    t0 = time.time()
    p = subprocess.run(PY + [str(HERE / 'free_runs.py'), str(ROOT / 'problems' / PROB / 'problem.py'), str(snap),
                             str(v / 'model_results' / f'round{k}')], capture_output=True, text=True,
                       encoding='utf8', timeout=1800)
    runs = {'start': t0, 'end': time.time(), 'ok': p.returncode == 0}
    a = agent(key, 'reviewer', k, REVIEW_FIRST if k == 1 else REVIEW_NEXT.format(k=k))
    rep = v / 'reports' / f'round{k}.md'
    reply = (out_dir(*key) / f'reviewer_reply_round{k}.md').read_text(encoding='utf8')
    md = rep.read_text(encoding='utf8') if rep.exists() else reply
    verdicts = re.findall(r'VERDICT:\s*(NO PROBLEM FOUND|PROBLEMS FOUND)', md) or \
        re.findall(r'VERDICT:\s*(NO PROBLEM FOUND|PROBLEMS FOUND)', reply)
    verdict = verdicts[-1] if verdicts else None
    return md, verdict == 'NO PROBLEM FOUND', {'reviewer': a, 'verdict': verdict, 'free_runs': runs,
                                              'report_file': rep.exists()}


# ---------------------------------------------------------------- one pipeline

def run(arm, rep):
    key = (arm, rep)
    state_f = out_dir(*key) / 'rounds.json'
    rounds = json.loads(state_f.read_text()) if state_f.exists() else []
    meta_f = out_dir(*key) / 'meta.json'
    meta = {'start': time.time(), 'model': MODEL, 'status': 'running'}
    meta_f.write_text(json.dumps(meta))
    k = len(rounds) + 1
    status = 'max rounds'
    while k <= MAX_ROUNDS:
        rec = {'round': k, 't_start': time.time()}
        seeded = (out_dir(*key) / 'seeded.json').exists()
        try:
            bfile = root(*key) / 'builder' / 'CLAUDE.md'
            fixer_round = arm == 'twofix' and k > 1 and route(rounds[-1]) == 'fixer'
            if seeded and k == 1:
                log(key, 'round 1: the shared first model (no collector or builder turn in this run)')
                rec['seeded'] = True
            elif fixer_round:
                log(key, f'round {k}: logic fixer starts')
                rec['route'] = 'fixer'
                rec['fixer'] = fixer_turn(key, k, rounds[-1], rounds)
            else:
                log(key, f'round {k}: collector starts')
                first_turn = not (out_dir(*key) / 'collector_session.txt').exists()
                rec['collector'] = agent(key, 'collector', k, COLLECTOR_FIRST if k == 1 else
                                         COLLECTOR_SEEDED if (seeded and k == 2 and first_turn) else
                                         COLLECTOR_SEEDED_LATE.format(j=k - 1, k=k) if (seeded and first_turn) else
                                         COLLECTOR_NEXT.format(j=k - 1, k=k))
            if k > 1 and not fixer_round:
                prev = (out_dir(*key) / f'builder_CLAUDE_round{k - 1}.md').read_text(encoding='utf8')
                h = handoff(prev, bfile.read_text(encoding='utf8'))
                fixes = []
                while h in ('says None', 'is missing') and len(fixes) < GUARD_TRIES:
                    log(key, f'round {k}: handoff guard: description changed but the change list {h}; '
                             f'collector asked to fill it in')
                    fixes.append({'problem': h, **agent(key, 'collector', f'{k}_fix{len(fixes) + 1}',
                                                        COLLECTOR_FIX.format(problem=h))})
                    h = handoff(prev, bfile.read_text(encoding='utf8'))
                rec['handoff'] = h
                if fixes:
                    rec['handoff_fixes'] = fixes
                if h == 'unchanged':
                    # no change ends nothing while the last report is not clean. Ask once more; if the
                    # description is still unchanged, the round passes with the same model and the same report.
                    log(key, f'round {k}: the collector left the System description unchanged; asked once more')
                    rec['no_change_retry'] = agent(key, 'collector', f'{k}_fix90', NO_CHANGE_AGAIN[arm].format(j=k - 1))
                    h = handoff(prev, bfile.read_text(encoding='utf8'))
                    fixes = []
                    while h in ('says None', 'is missing') and len(fixes) < GUARD_TRIES:
                        fixes.append({'problem': h, **agent(key, 'collector', f'{k}_fix{len(fixes) + 91}',
                                                            COLLECTOR_FIX.format(problem=h))})
                        h = handoff(prev, bfile.read_text(encoding='utf8'))
                    rec['handoff'] = h
                    if h == 'unchanged':
                        last = rounds[-1]
                        shutil.copy(bfile, out_dir(*key) / f'builder_CLAUDE_round{k}_unchanged.md')
                        shutil.copy(bfile, out_dir(*key) / f'builder_CLAUDE_round{k}.md')
                        snap = out_dir(*key) / f'round{k}'
                        if snap.exists():
                            shutil.rmtree(snap)
                        shutil.copytree(out_dir(*key) / f'round{last["round"]}', snap)
                        md = ((root(*key) / 'collector' / 'from_test' / f'round{k - 1}.md').read_text(encoding='utf8'))
                        md = NO_CHANGE_REPORT[arm].format(k=k, j=k - 1) + md
                        (root(*key) / 'collector' / 'from_test' / f'round{k}.md').write_text(md, encoding='utf8')
                        (out_dir(*key) / f'report_round{k}.md').write_text(md, encoding='utf8')
                        rec.update({f: last[f] for f in ('score', 'verdict') if f in last})
                        rec.update(no_change=True, report_clean=False, t_end=time.time())
                        rounds.append(rec)
                        state_f.write_text(json.dumps(rounds, indent=1))
                        log(key, f'round {k}: description still unchanged; same model and report '
                                 f'(no build, no test); spent by this pipeline ${spent(pid(*key)):.2f}')
                        k += 1
                        continue
            shutil.copy(bfile, out_dir(*key) / f'builder_CLAUDE_round{k}.md')
            if not (seeded and k == 1) and not fixer_round:
                log(key, f'round {k}: builder starts')
                rec['builder'] = agent(key, 'builder', k, BUILDER_FIRST if k == 1 else BUILDER_NEXT)
            snap = out_dir(*key) / f'round{k}'
            if (snap / 'sim').exists():
                shutil.rmtree(snap / 'sim')
            shutil.copytree(root(*key) / 'builder' / 'sim', snap / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
            log(key, f'round {k}: checker starts')
            t0 = rec['checker_start'] = time.time()
            if arm == 'twofix':
                rec['gate'] = gate(rounds)
                md, clean, extra = check_staged(key, k, snap, rec['gate'])
            else:
                md, clean, extra = check_review(key, k, snap)
            rec['checker_end'] = time.time()
            rec['checker_seconds'] = round(time.time() - t0, 1)
            rec.update(extra)
        except Exception as e:
            log(key, f'round {k}: failed: {e}')
            status = f'failed: {e}'
            break
        (root(*key) / 'collector' / 'from_test' / f'round{k}.md').write_text(md, encoding='utf8')
        (out_dir(*key) / f'report_round{k}.md').write_text(md, encoding='utf8')
        rec['report_clean'] = clean
        rec['t_end'] = time.time()
        rounds.append(rec)
        state_f.write_text(json.dumps(rounds, indent=1))
        if arm == 'twofix':
            sc = rec['score']
            what = f'stage reached {sc["stage_reached"]}, ' + ', '.join(
                f'stage {n} ' + ('pass' if v.get('passed') else 'fail') for n, v in sc['stages'].items())
        else:
            what = rec['verdict']
        log(key, f'round {k}: {what}; spent by this pipeline ${spent(pid(*key)):.2f}')
        if clean:
            status = 'own report clean'
            break
        if arm == 'twofix' and rec['score'].get('stop'):
            status = rec['score']['stop']
            log(key, f'round {k}: stop: {status}')
            break
        k += 1
    meta.update(end=time.time(), status=status, rounds=len(rounds))
    meta_f.write_text(json.dumps(meta))
    log(key, f'finished: {status}; {(meta["end"] - meta["start"]) / 60:.1f} min')


def logic_rejections(rounds):
    """The number of earlier rounds in which stage 1 passed and stage 2 rejected with the largest share on the logic."""
    n = 0
    for rec in rounds:
        st = {int(i): v for i, v in (rec.get('score') or {}).get('stages', {}).items()}
        if rec.get('no_change') or not st.get(1, {}).get('passed') or not st.get(2) or st[2].get('passed'):
            continue
        imp = st[2].get('importance') or {}
        n += bool(imp) and max(imp, key=imp.get) == 'Logic'
    return n


def gate(rounds):
    """The stage-1 pass rate for the next check: STAGE_PASS, one point higher for every logic rejection so far."""
    return round(min(GATE_MAX, STAGE_PASS + GATE_STEP * logic_rejections(rounds)), 4)


def route(rec):
    """Arm 'twofix': who acts on the report of round rec. 'fixer' for every logic problem (stage 1 not passing; stage 2
    rejecting with the largest importance share on the logic), else 'collector' (an input model)."""
    st = {int(n): v for n, v in rec['score']['stages'].items()}
    if not st[1].get('passed'):
        return 'fixer'
    imp = st.get(2, {}).get('importance') or {}
    if st.get(2) and not st[2].get('passed') and imp and max(imp, key=imp.get) == 'Logic':
        return 'fixer'
    return 'collector'


def fixer_turn(key, k, last, rounds_so_far=()):
    """Arm 'twofix': the logic fixer works on a copy of the builder's sim/ (and surrogates/) in its own folder, with
    the round k-1 report; its sim/ then replaces the builder's. The input models (fit.py, params.json) are put back if
    it changed them."""
    r = root(*key)
    fx, bd = r / 'fixer', r / 'builder'
    ign = shutil.ignore_patterns('__pycache__')
    for d in ('sim', 'surrogates'):
        if (fx / d).exists():
            shutil.rmtree(fx / d)
        if (bd / d).exists():
            shutil.copytree(bd / d, fx / d, ignore=ign)
    (fx / 'description.md').write_text(section((bd / 'CLAUDE.md').read_text(encoding='utf8')), encoding='utf8')
    md = (r / 'collector' / 'from_test' / f'round{k - 1}.md').read_text(encoding='utf8')
    st = {int(n): v for n, v in last['score']['stages'].items()}
    if st[1].get('passed'):
        md = FIXER_S2.format(share=st[2]['importance']['Logic'], gate=gate(rounds_so_far)) + md
    md = md.replace("in the builder's `surrogates/`", 'in `surrogates/`').replace("builder's `surrogates/`", '`surrogates/`')
    (fx / 'report.md').write_text(md, encoding='utf8')
    keep = {n: (bd / 'sim' / n).read_bytes() for n in ('fit.py', 'params.json') if (bd / 'sim' / n).exists()}
    res = agent(key, 'fixer', k, FIXER_MSG)
    restored = [n for n, b in keep.items() if not (fx / 'sim' / n).exists() or (fx / 'sim' / n).read_bytes() != b]
    for n in restored:
        (fx / 'sim' / n).write_bytes(keep[n])
    if restored:
        log(key, f'round {k}: the fixer changed {restored}; put back')
    shutil.rmtree(bd / 'sim')
    shutil.copytree(fx / 'sim', bd / 'sim', ignore=ign)
    shutil.copy(fx / 'log.md', out_dir(*key) / f'fixer_log_round{k}.md')
    # the fixer keeps the logic rules of the System description in line with the code (2026-12-15): its description.md
    # replaces the builder's System description, if it is still one
    btext = (bd / 'CLAUDE.md').read_text(encoding='utf8')
    old, new = section(btext), (fx / 'description.md').read_text(encoding='utf8').rstrip() + '\n\n'
    described = new.startswith('## System description') and description(new + '## End\n')[0]
    if described and new.strip() != old.strip():
        (bd / 'CLAUDE.md').write_text(btext.replace(old, new), encoding='utf8')
        shutil.copy(fx / 'description.md', out_dir(*key) / f'fixer_description_round{k}.md')
        log(key, f'round {k}: the fixer updated the System description')
    elif not described:
        log(key, f'round {k}: the fixer\'s description.md is not a System description; not used')
    return {**res, 'restored': restored, 'description_updated': bool(described) and new.strip() != old.strip()}


def post(arm, rep):
    """Score the final model with our full test on days 1-15 and on the held-out days 16-30, and with the joint output
    test on the held-out days. Earlier rounds are not scored again (their entries in 'scores' are {'scored': False})."""
    key = (arm, rep)
    rounds = json.loads((out_dir(*key) / 'rounds.json').read_text())
    scores = []
    for rec in rounds:
        k = rec['round']
        if k != rounds[-1]['round']:
            scores.append({'scored': False})
            continue
        try:
            scores.append(score(arm, rep, k, out_dir(*key) / f'round{k}')[1])
        except Exception as e:
            scores.append({'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-800:]})
    res = {'scores': scores}
    k = rounds[-1]['round']
    try:
        _, s = score(arm, rep, k, out_dir(*key) / f'round{k}', split='certify')
        res['heldout'] = s
    except Exception as e:
        res['heldout_error'] = str(e)[-800:]
    try:                                          # the joint output test on the held-out days
        _, j = joint_part(arm, rep, k, out_dir(*key) / f'round{k}', split='certify',
                          tag=f'{pid(arm, rep)}_round{k}_joint_heldout')
        res['joint_heldout'] = {x: j[x] for x in ('n_rejected', 'rows', 'importance', 'seconds')}
    except Exception as e:
        res['joint_heldout_error'] = str(e)[-800:]
    (out_dir(*key) / 'post.json').write_text(json.dumps(res, indent=1))
    print(pid(*key), [x.get('mismatch_steps') for x in scores], [x.get('rejections') for x in scores],
          res.get('heldout', {}).get('rejections'), flush=True)


# ---------------------------------------------------------------- recording: time and tokens

TURN_FIELDS = ['pipeline', 'problem', 'arm', 'rep', 'round', 'agent', 'fix', 'try', 'start', 'wall_s', 'api_s', 'non_api_s',
               'tool_s', 'api_calls', 'tool_calls', 'input_tokens', 'output_tokens', 'thinking_tokens',
               'cache_read_tokens', 'cache_write_tokens', 'cache_write_5m_tokens', 'cache_write_1h_tokens',
               'max_prompt_tokens', 'cost_usd', 'is_error', 'models']
TEST_FIELDS = ['pipeline', 'problem', 'arm', 'rep', 'round', 'in_loop', 'replay_wall_s', 'subtrace_wall_s',
               'inputs_wall_s', 'joint_wall_s', 'total_wall_s']


def _ts(s):
    from datetime import datetime
    return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


def usage():
    turns, tests = [], []
    for d in sorted(out_root().glob(f'{PROB.upper()}_L1_*_rep*')):
        m = re.match(rf'{PROB.upper()}_L1_(\w+?)_rep(\d+)$', d.name)
        base = {'pipeline': d.name, 'problem': PROB.upper(), 'arm': m[1], 'rep': int(m[2])}
        for who in ('collector', 'builder', 'reviewer', 'fixer'):
            files = []
            for f in d.glob(f'{who}_transcript_round*.jsonl'):
                # round<k>[_fix<i>][_try<j>]: _fix<i> is a handoff-guard turn of the collector after its round-k turn
                g = re.match(rf'{who}_transcript_round(\d+)(?:_fix(\d+))?(?:_try(\d+))?\.jsonl', f.name)
                files.append((int(g[1]), int(g[2] or 0), int(g[3] or 1), f))
            cost0 = api0 = 0.0                      # a resumed session reports running totals for these two
            for k, fix, t, f in sorted(files):
                if who in ('builder', 'fixer'):
                    cost0 = api0 = 0.0              # a fresh session every round
                msgs, order, tools, tool_s, last_tool, first_t, res = {}, [], {}, 0.0, None, None, None
                for line in f.read_text(encoding='utf8', errors='replace').splitlines():
                    try:
                        e = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if not isinstance(e, dict):
                        continue
                    if first_t is None and e.get('timestamp'):
                        first_t = e['timestamp']
                    if e.get('type') == 'assistant':
                        i = e['message']['id']
                        if i not in msgs:
                            order.append(i)
                            tools[i] = []
                        msgs[i] = (e['message'].get('usage') or {}, e.get('timestamp'))
                        uses = [c['name'] for c in e['message'].get('content', []) if c.get('type') == 'tool_use']
                        tools[i] += uses
                        if uses and e.get('timestamp'):
                            last_tool = _ts(e['timestamp'])
                    elif e.get('type') == 'user' and e.get('timestamp'):
                        if last_tool is not None:
                            tool_s += max(_ts(e['timestamp']) - last_tool, 0)
                            last_tool = _ts(e['timestamp'])
                    elif e.get('type') == 'result':
                        res = e
                prompt = 0
                for i in order:
                    u, _ = msgs[i]
                    prompt = max(prompt, sum(u.get(x) or 0 for x in ('input_tokens', 'cache_read_input_tokens',
                                                                     'cache_creation_input_tokens')))
                if res is None:
                    continue
                u = res.get('usage') or {}
                cc = u.get('cache_creation') or {}
                cost, api = res.get('total_cost_usd') or 0.0, (res.get('duration_api_ms') or 0) / 1000
                dc = cost - cost0 if cost >= cost0 else cost
                da = api - api0 if api >= api0 else api
                cost0, api0 = cost, api
                wall = (res.get('duration_ms') or 0) / 1000
                turns.append({**base, 'round': k, 'agent': who, 'fix': fix, 'try': t, 'start': first_t, 'wall_s': round(wall, 1),
                              'api_s': round(da, 1), 'non_api_s': round(wall - da, 1), 'tool_s': round(tool_s, 1),
                              'api_calls': len(order), 'tool_calls': sum(len(v) for v in tools.values()),
                              'input_tokens': u.get('input_tokens'), 'output_tokens': u.get('output_tokens'),
                              'thinking_tokens': (u.get('output_tokens_details') or {}).get('thinking_tokens'),
                              'cache_read_tokens': u.get('cache_read_input_tokens'),
                              'cache_write_tokens': u.get('cache_creation_input_tokens'),
                              'cache_write_5m_tokens': cc.get('ephemeral_5m_input_tokens'),
                              'cache_write_1h_tokens': cc.get('ephemeral_1h_input_tokens'),
                              'max_prompt_tokens': prompt, 'cost_usd': round(dc, 6), 'is_error': res.get('is_error'),
                              'models': ' '.join(sorted(res.get('modelUsage') or {}))})
        rounds = json.loads((d / 'rounds.json').read_text()) if (d / 'rounds.json').exists() else []
        for rec in rounds:
            if base['arm'] == 'twofix':               # the stages run in the loop, each its own report
                rs = [test_dir() / 'reports' / f'{d.name}_round{rec["round"]}_s{n}' / 'report.json' for n in (1, 2)]
                rs = [json.loads(x.read_text(encoding='utf8')) for x in rs if x.exists()]
                if rs:
                    g = lambda key: sum(r.get(key) or 0 for r in rs) or None  # noqa: E731
                    tests.append({**base, 'round': rec['round'], 'in_loop': True, 'replay_wall_s': g('replay_seconds'),
                                  'subtrace_wall_s': g('subtrace_seconds'), 'inputs_wall_s': g('inputs_seconds'),
                                  'joint_wall_s': rs[1].get('seconds') if len(rs) > 1 else None,
                                  'total_wall_s': g('seconds')})
                continue
            f = test_dir() / 'reports' / f'{d.name}_round{rec["round"]}' / 'report.json'
            if f.exists():
                r = json.loads(f.read_text(encoding='utf8'))
                tests.append({**base, 'round': rec['round'], 'in_loop': False,
                              'replay_wall_s': r.get('replay_seconds'), 'subtrace_wall_s': r.get('subtrace_seconds'),
                              'inputs_wall_s': r.get('inputs_seconds'), 'total_wall_s': r.get('seconds')})
    for name, fields, rows in (('usage_turns', TURN_FIELDS, turns), ('usage_tests', TEST_FIELDS, tests)):
        with open(out_root() / f'{name}.csv', 'w', newline='', encoding='utf8') as f:
            w = csv.DictWriter(f, fields)
            w.writeheader()
            w.writerows(rows)
        print(name, len(rows), 'rows')
    print('cost from transcripts $%.4f, from the ledger $%.4f' % (sum(t['cost_usd'] for t in turns), spent()))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['setup', 'run', 'post', 'usage', 'shared'])
    ap.add_argument('--problem', required=True, choices=list(SYSTEMS))
    ap.add_argument('--arm', choices=ARMS + ('shared',))
    ap.add_argument('--arms', nargs='+', default=list(ARMS))
    ap.add_argument('--rep', type=int)
    ap.add_argument('--reps', type=int, nargs='+', default=[1])
    a = ap.parse_args()
    PROB = a.problem
    out_root().mkdir(parents=True, exist_ok=True)
    if a.cmd == 'usage':
        usage()
    elif a.cmd == 'shared':
        shared()
    elif a.cmd == 'setup':
        setup(a.reps, a.arms)
    elif a.cmd == 'run':
        run(a.arm, a.rep)
    else:
        post(a.arm, a.rep)
