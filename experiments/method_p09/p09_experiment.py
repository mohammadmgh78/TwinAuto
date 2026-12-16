"""P09 (help desk where a back-office agent helps on the phones), two errors: our test against an LLM reviewer.

Case 1: the documents say Agent 3 goes back to the back office as soon as it finishes a call and nobody is waiting
(true: it stays on the phones for 10 minutes after finishing a call), and that service is the same for all agents
(true: lognormal, mean 3 for Agents 1 and 2, mean 6 for Agent 3). One logic error and one input-model error.
Haiku 5.5 for every agent, with thinking summaries recorded (--thinking-display summarized).

Order in every round: collector -> builder -> checker (our test, or the LLM reviewer) -> report to the collector.
Round 1: the collector copies the decision maker's document (the families are named there). It diagnoses, with the data
if needed, only once it has a report. Arm B's reviewer sees the documents, the real event log and outputs, and the event
logs and outputs of free runs of the model (free_runs.py): no code, description, recorded states or fixed inputs.

  python -I experiments/method_p09/p09_experiment.py setup --level 1 --reps 1 2
  python -I experiments/method_p09/p09_experiment.py batch --level 1 --reps 1 2
  python -I experiments/method_p09/p09_experiment.py post --level 1 --arm review --rep 1
  python -I experiments/method_p09/p09_experiment.py usage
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
PROJECT = HERE.parent.parent
RUNS = Path('C:/TwinAutoRuns')
TEST = RUNS / 'P09_test'
SET = 'p09'
PREFIX = 'P09'
OUT = PROJECT / 'results' / 'agent_runs_p09'
LEDGER = OUT / 'ledger.jsonl'
MODEL = 'claude-haiku-5-5'
THINKING = ['--thinking-display', 'summarized']
MAX_ROUNDS = 8
COST_CAP = 5.0
TURN_TIMEOUT = 45 * 60
ARMS = ('replay', 'review')
DIRECTED = 'replay2'   # our framework with directed correction: Part 3 in the report, directed collector and
                       # builder instructions, a fresh builder session every round (added 2026-11-26)
BUILDER_DIRECTED = ('Read CLAUDE.md from disk and rebuild: change exactly what the subsection "Changes from the '
                    'previous version" of the System description lists. End your message with READY FOR REVIEW '
                    'and list the files you read.')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


P01DIR = HERE.parent / 'method_p01_full'
CE = _load('collector_experiment', P01DIR / 'collector_experiment.py')   # messages, AE, ia
AE, ia = CE.AE, CE.ia
AE.TEST = TEST
FR = _load('free_runs', HERE / 'free_runs.py')
NOTE = """# Note from the decision maker

I am not available to answer questions while you work on this model. What I wrote in `user_prompt.md` is my best knowledge of how the help desk works, but parts of it may be out of date.

- In round 1, write what `user_prompt.md` says: the logic and the distribution families.
- If a validation report clearly contradicts what I wrote, follow the evidence. Record the decision in `conversation.md` as taken under this note, with the evidence.
- Do not wait for my answers: write the description and finish your round.
"""

REVIEW_FIRST = ('Read CLAUDE.md and review round 1: the results of the round-1 model are in model_results/round1/. '
                'Write reports/round1.md.')
REVIEW_NEXT = ('The results of the round-{k} model are in model_results/round{k}/. Review it and write '
               'reports/round{k}.md.')
REVIEW_SECTION = """## Reading a validation report

Each report is written by an independent reviewer who looked at the documents, the recorded data (event log and outputs) and the results of the builder's model when it runs on its own (its event logs and outputs). It lists the problems found, each with what the model does, what the real system does, the evidence and what the rule should be, then what was checked and found correct, and ends with a verdict: `VERDICT: PROBLEMS FOUND` or `VERDICT: NO PROBLEM FOUND`. In the report, times are in minutes from the start of the day and customers are numbered within the day in order of arrival.

"""


def pid(level, arm, rep):
    return f'{PREFIX}_L{level}_{arm}_rep{rep}'


def root(level, arm, rep):
    return RUNS / pid(level, arm, rep)


def out_dir(level, arm, rep):
    d = OUT / pid(level, arm, rep)
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(key, msg):
    line = f'{time.strftime("%H:%M:%S")} {msg}'
    with open(out_dir(*key) / 'loop.log', 'a', encoding='utf8') as f:
        f.write(line + '\n')
    print(f'[{pid(*key)}] {line}', flush=True)


# ---------------------------------------------------------------- setup

def collector_text(text, arm):
    """Arm B's collector instructions differ from arm A's only in how to read a report."""
    if arm in ('replay', DIRECTED):
        return text
    a = text.index('## Reading a validation report')
    b = text.index('## Talking with the decision maker')
    text = text[:a] + REVIEW_SECTION + text[b:]
    for old, new in [('If a report shows no mismatch, no error and no rejected test, and nothing new',
                      'If a report finds no problem, and nothing new'),
                     ('If it shows any of these, do not end', 'If it finds a problem, do not end')]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def setup(level, reps, arms=ARMS):
    sys.path.insert(0, str(HERE))
    from export import export_data
    with open(TEST / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    prompt = (HERE / 'prompts' / f'case{level}.md').read_text(encoding='utf8')
    for arm in arms:
        for rep in reps:
            r = root(level, arm, rep)
            if r.exists():
                raise SystemExit(f'{r} exists')
            bd, co = r / 'builder', r / 'collector'
            for d in ('sim', 'tmp'):
                (bd / d).mkdir(parents=True)
            for d in ('documents', 'spec', 'from_test', 'tmp'):
                (co / d).mkdir(parents=True)
            export_data(data['repair'], bd / 'data', events=True)
            export_data(data['repair'], co / 'data', events=True)
            (co / 'documents' / 'user_prompt.md').write_text(prompt, encoding='utf8')
            (co / 'documents' / 'decision_maker_note.md').write_text(NOTE, encoding='utf8')
            (co / 'log.md').write_text('# Collector log\n', encoding='utf8')
            (co / 'conversation.md').write_text('# Conversation with the decision maker\n', encoding='utf8')
            sfx = '_directed' if arm == DIRECTED else ''
            (bd / 'CLAUDE.md').write_text((HERE / f'builder_CLAUDE{sfx}.md').read_text(encoding='utf8')
                                          .replace('{folder}', str(bd)), encoding='utf8')
            text = (HERE / f'collector_CLAUDE{sfx}.md').read_text(encoding='utf8')
            text = text.replace('{folder}', str(co)).replace('{builder_claude}', str(bd / 'CLAUDE.md'))
            (co / 'CLAUDE.md').write_text(collector_text(text, arm), encoding='utf8')
            if arm == 'review':
                v = r / 'reviewer'
                for d in ('model_results', 'reports', 'tmp'):
                    (v / d).mkdir(parents=True)
                shutil.copytree(co / 'documents', v / 'documents')
                FR.real_data(data['repair'], v / 'data')
                (v / 'CLAUDE.md').write_text((HERE / 'reviewer_CLAUDE.md').read_text(encoding='utf8')
                                             .replace('{folder}', str(v)), encoding='utf8')
            print('ready', r)


# ---------------------------------------------------------------- agents

def spent():
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)['cost'] for l in LEDGER.read_text(encoding='utf8').splitlines() if l.strip())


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
    """One turn of an agent, resuming its own session. Returns time and the cost of this turn only."""
    out = out_dir(*key)
    cwd = root(*key) / who
    sid, tot = out / f'{who}_session.txt', out / f'{who}_total.txt'
    env = {v: os.environ[v] for v in ia.KEEP_ENV if v in os.environ}
    t0, attempts = time.time(), []
    for attempt in range(1, 4):
        if spent() >= COST_CAP:
            raise RuntimeError(f'cost cap of ${COST_CAP} reached')
        cmd = [ia.CLAUDE, '-p', message]
        fresh = who == 'builder' and key[1] == DIRECTED       # a new session every round
        if sid.exists() and not fresh:
            cmd += ['--resume', sid.read_text().strip()]
        cmd += ia.FLAGS + ['--model', MODEL] + THINKING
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
            with open(LEDGER, 'a', encoding='utf8') as f:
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

def free_runs(snap, dst):
    """The submitted model on its own: event logs and outputs of 10 x 15 days."""
    p = subprocess.run([sys.executable, '-I', str(HERE / 'free_runs.py'), str(snap), str(dst)], capture_output=True,
                       text=True, encoding='utf8', timeout=1800)
    return p.returncode == 0


def check_replay(key, k, snap):
    level, arm, rep = key
    try:
        md, s = AE.score(f'C8{level}_{arm}', rep, k, snap)
    except Exception as e:
        md, s = (f'## Validation results (round{k})\n\nThe test could not run the simulator:\n\n```\n{e}\n```\n',
                 {'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-1000:]})
    md = AE.deliverable(md.replace(f'P01F_C8{level}_{arm}_rep{rep}_round{k}', f'round{k}'), 'replay')
    return md, bool(s['passed']), {'score': s}


def score_directed(level, arm, rep, k, snap, split='repair'):
    """Our test with Part 3 (input streams checked directly). Clean = no mismatch, no rejected test, no rejected
    stream. Accuracy (tests rejected) is Part 2, as for every arm."""
    tag = f'P01F_C8{level}_{arm}_rep{rep}_round{k}'
    args = AE.PY + ['run_test.py', '--tag', tag, '--model', str(snap), '--R', str(AE.R_TEST), '--B', '50',
                    '--overwrite', '--split', split, '--inputs']
    p = subprocess.run(args, cwd=TEST, capture_output=True, text=True, encoding='utf8')
    rep_dir = TEST / 'reports' / (tag if split == 'repair' else tag + '_heldout')
    if not (rep_dir / 'report.json').exists():
        raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])
    res = json.loads((rep_dir / 'report.json').read_text(encoding='utf8'))
    md = (rep_dir / 'report.md').read_text(encoding='utf8')
    rp, st, inp = res.get('replay'), res.get('subtrace'), res.get('inputs')
    mism = rp['n_mismatch_steps'] if rp else None
    rej = sum(r['p_holm'] < 0.05 for r in st['rows']) if st else None
    irej = inp['n_rejected'] if inp else None
    passed = rp is not None and st is not None and inp is not None and mism == 0 and rej == 0 and irej == 0
    return md, {'mismatch_steps': mism, 'rejections': rej, 'input_streams_rejected': irej, 'passed': passed,
                'replay_counts': {c: v[1] for c, v in rp['counts'].items()} if rp else None}


def check_directed(key, k, snap):
    level, arm, rep = key
    try:
        md, s = score_directed(level, arm, rep, k, snap)
    except Exception as e:
        md, s = (f'## Validation results (round{k})\n\nThe test could not run the simulator:\n\n```\n{e}\n```\n',
                 {'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-1000:]})
    md = AE.deliverable(md.replace(f'P01F_C8{level}_{arm}_rep{rep}_round{k}', f'round{k}'), 'replay')
    return md, bool(s['passed']), {'score': s}


def check_review(key, k, snap):
    v = root(*key) / 'reviewer'
    t0 = time.time()
    ok = free_runs(snap, v / 'model_results' / f'round{k}')
    runs = {'start': t0, 'end': time.time(), 'ok': ok}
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

def run(level, arm, rep):
    key = (level, arm, rep)
    state_f = out_dir(*key) / 'rounds.json'
    rounds = json.loads(state_f.read_text()) if state_f.exists() else []
    meta_f = out_dir(*key) / 'meta.json'
    meta = {'start': time.time(), 'model': MODEL, 'status': 'running'}
    meta_f.write_text(json.dumps(meta))
    k = len(rounds) + 1
    status = 'max rounds'
    while k <= MAX_ROUNDS:
        rec = {'round': k, 't_start': time.time()}
        try:
            log(key, f'round {k}: collector starts')
            rec['collector'] = agent(key, 'collector', k, CE.COLLECTOR_FIRST if k == 1
                                     else CE.COLLECTOR_NEXT.format(j=k - 1, k=k))
            shutil.copy(root(*key) / 'builder' / 'CLAUDE.md', out_dir(*key) / f'builder_CLAUDE_round{k}.md')
            log(key, f'round {k}: builder starts')
            rec['builder'] = agent(key, 'builder', k, CE.BUILDER_FIRST if k == 1 else
                                   (BUILDER_DIRECTED if arm == DIRECTED else CE.BUILDER_NEXT))
            snap = out_dir(*key) / f'round{k}'
            if (snap / 'sim').exists():
                shutil.rmtree(snap / 'sim')
            shutil.copytree(root(*key) / 'builder' / 'sim', snap / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
            log(key, f'round {k}: checker starts')
            t0 = rec['checker_start'] = time.time()
            md, clean, extra = (check_directed if arm == DIRECTED else
                                check_replay if arm == 'replay' else check_review)(key, k, snap)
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
        what = (f'mismatches {rec["score"].get("mismatch_steps")}, rejections {rec["score"].get("rejections")}'
                if arm != 'review' else rec['verdict'])
        log(key, f'round {k}: {what}; total spent by all pipelines ${spent():.2f}')
        if clean:
            status = 'own report clean'
            break
        k += 1
    meta.update(end=time.time(), status=status, rounds=len(rounds))
    meta_f.write_text(json.dumps(meta))
    log(key, f'finished: {status}; {(meta["end"] - meta["start"]) / 60:.1f} min')


def batch(level, reps):
    procs = [(arm, rep, subprocess.Popen([sys.executable, '-I', str(Path(__file__).resolve()), 'run', '--level',
                                          str(level), '--arm', arm, '--rep', str(rep)], cwd=PROJECT,
                                         stdin=subprocess.DEVNULL))
             for rep in reps for arm in ARMS]
    for _, _, p in procs:
        p.wait()
    print('batch finished; total spent $%.2f' % spent())


def ensemble_crps(folder, records, R=100, seed=5):
    import types
    import numpy as np
    sys.path.insert(0, str(TEST))
    from engine import runner
    cwd = os.getcwd()
    os.chdir(folder)
    sys.path.insert(0, str(Path(folder) / 'sim'))
    try:
        mod = _load(f'm{abs(hash(str(folder)))}', Path(folder) / 'sim' / 'simulator.py')
        cand = types.SimpleNamespace(simulate_period=lambda st, p, fx, m, rng: {
            'y': tuple(float('nan') if v is None else float(v) for v in mod.simulate_period(st, p, fx, rng)['y'])})
        reps = runner.run_config(cand, records, (0, 0), R, None, np.random.default_rng(seed),
                                 ('arrivals', 'service'))['reps']
    finally:
        os.chdir(cwd)
        sys.path.pop(0)
    y = np.array([r['y'] for r in records], dtype=float)
    return [AE.crps(reps[:, :, k], y[:, k]) for k in range(4)]


def post(level, arm, rep):
    """Score every round of arm B with our test (arm A is scored in the loop), and the final model held out."""
    key = (level, arm, rep)
    rounds = json.loads((out_dir(*key) / 'rounds.json').read_text())
    scores = []
    for rec in rounds:
        k = rec['round']
        if arm != 'review':
            scores.append(rec['score'])
            continue
        try:
            scores.append(AE.score(f'C8{level}_{arm}', rep, k, out_dir(*key) / f'round{k}')[1])
        except Exception as e:
            scores.append({'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-800:]})
    res = {'scores': scores}
    k = rounds[-1]['round']
    snap = out_dir(*key) / f'round{k}'
    try:
        _, s = AE.score(f'C8{level}_{arm}', rep, k, snap, split='certify')
        with open(TEST / 'data' / 'history.pkl', 'rb') as f:
            data = pickle.load(f)
        c = ensemble_crps(snap, data['certify'])
        cref = ensemble_crps(HERE / 'harness_runs' / 'correct', data['certify'])
        res.update(heldout=s, crps_ratio=[x / y for x, y in zip(c, cref)])
    except Exception as e:
        res['heldout_error'] = str(e)[-800:]
    (out_dir(*key) / 'post.json').write_text(json.dumps(res, indent=1))
    print(pid(*key), [x.get('mismatch_steps') for x in scores], [x.get('rejections') for x in scores],
          res.get('crps_ratio'), flush=True)


# ---------------------------------------------------------------- recording: time and tokens

TURN_FIELDS = ['pipeline', 'level', 'arm', 'rep', 'round', 'agent', 'try', 'start', 'wall_s', 'api_s', 'non_api_s',
               'tool_s', 'api_calls', 'tool_calls', 'input_tokens', 'output_tokens', 'thinking_tokens',
               'cache_read_tokens', 'cache_write_tokens', 'cache_write_5m_tokens', 'cache_write_1h_tokens',
               'max_prompt_tokens', 'cost_usd', 'is_error', 'models']
CALL_FIELDS = ['pipeline', 'level', 'arm', 'rep', 'round', 'agent', 'try', 'call', 'time', 'input_tokens',
               'cache_read_tokens', 'cache_write_tokens', 'prompt_tokens', 'tools']
TEST_FIELDS = ['pipeline', 'level', 'arm', 'rep', 'round', 'in_loop', 'replay_wall_s', 'replay_cpu_s',
               'subtrace_wall_s', 'subtrace_cpu_s', 'total_wall_s']


def _ts(s):
    from datetime import datetime
    return datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()


def usage():
    """Write usage_turns.csv (one agent turn per row), usage_calls.csv (one API call per row; output tokens are
    only reported per turn) and usage_tests.csv (run time of our test). Reads the saved transcripts."""
    turns, calls, tests = [], [], []
    for d in sorted(OUT.glob(f'{PREFIX}_L*_rep*')):
        m = re.match(rf'{PREFIX}_L(\d)_(\w+?)_rep(\d+)$', d.name)
        base = {'pipeline': d.name, 'level': int(m[1]), 'arm': m[2], 'rep': int(m[3])}
        for who in ('collector', 'builder', 'reviewer'):
            files = []
            for f in d.glob(f'{who}_transcript_round*.jsonl'):
                g = re.match(rf'{who}_transcript_round(\d+)(?:_try(\d+))?\.jsonl', f.name)
                files.append((int(g[1]), int(g[2] or 1), f))
            cost0 = api0 = 0.0                              # a resumed session reports running totals for these two
            for k, t, f in sorted(files):
                if base['arm'] == DIRECTED and who == 'builder':
                    cost0 = api0 = 0.0                      # a fresh session every round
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
                for n, i in enumerate(order, 1):
                    u, ts = msgs[i]
                    p = sum(u.get(x) or 0 for x in ('input_tokens', 'cache_read_input_tokens',
                                                    'cache_creation_input_tokens'))
                    prompt = max(prompt, p)
                    calls.append({**base, 'round': k, 'agent': who, 'try': t, 'call': n, 'time': ts,
                                  'input_tokens': u.get('input_tokens'),
                                  'cache_read_tokens': u.get('cache_read_input_tokens'),
                                  'cache_write_tokens': u.get('cache_creation_input_tokens'), 'prompt_tokens': p,
                                  'tools': ' '.join(tools[i])})
                if res is None:
                    continue
                u = res.get('usage') or {}
                cc = u.get('cache_creation') or {}
                cost, api = res.get('total_cost_usd') or 0.0, (res.get('duration_api_ms') or 0) / 1000
                dc = cost - cost0 if cost >= cost0 else cost
                da = api - api0 if api >= api0 else api
                cost0, api0 = cost, api
                wall = (res.get('duration_ms') or 0) / 1000
                turns.append({**base, 'round': k, 'agent': who, 'try': t, 'start': first_t, 'wall_s': round(wall, 1),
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
            tag = f'P01F_C8{base["level"]}_{base["arm"]}_rep{base["rep"]}_round{rec["round"]}'
            f = TEST / 'reports' / tag / 'report.json'
            if f.exists():
                r = json.loads(f.read_text(encoding='utf8'))
                tests.append({**base, 'round': rec['round'], 'in_loop': base['arm'] != 'review',
                              'replay_wall_s': r.get('replay_seconds'), 'replay_cpu_s': r.get('replay_cpu_seconds'),
                              'subtrace_wall_s': r.get('subtrace_seconds'),
                              'subtrace_cpu_s': r.get('subtrace_cpu_seconds'), 'total_wall_s': r.get('seconds')})
    for name, fields, rows in (('usage_turns', TURN_FIELDS, turns), ('usage_calls', CALL_FIELDS, calls),
                               ('usage_tests', TEST_FIELDS, tests)):
        with open(OUT / f'{name}.csv', 'w', newline='', encoding='utf8') as f:
            w = csv.DictWriter(f, fields)
            w.writeheader()
            w.writerows(rows)
        print(name, len(rows), 'rows')
    led = sum(json.loads(l)['cost'] for l in LEDGER.read_text(encoding='utf8').splitlines() if l.strip())
    print('cost from transcripts $%.4f, from the ledger $%.4f' % (sum(t['cost_usd'] for t in turns), led))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['setup', 'run', 'batch', 'post', 'usage'])
    ap.add_argument('--level', type=int)
    ap.add_argument('--arm', choices=ARMS + (DIRECTED,))
    ap.add_argument('--arms', nargs='+', default=list(ARMS))
    ap.add_argument('--rep', type=int)
    ap.add_argument('--reps', type=int, nargs='+', default=[1])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.cmd == 'usage':
        usage()
    elif a.cmd == 'setup':
        setup(a.level, a.reps, a.arms)
    elif a.cmd == 'run':
        run(a.level, a.arm, a.rep)
    elif a.cmd == 'batch':
        batch(a.level, a.reps)
    else:
        post(a.level, a.arm, a.rep)
