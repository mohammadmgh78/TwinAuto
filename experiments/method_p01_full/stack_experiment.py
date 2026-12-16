"""Stacked-error experiment on P01: our test against an LLM reviewer, Haiku 5.5 for every agent.

Two sets of cases (--set): p01n (default, stack_prompts/case<n>.md) and the first one, p01s (level<n>.md).
p01n, errors in the decision maker's documents, each case adds one:
  1  Server 2 threshold 5 (true 3)
  2  + exponential service times (true: lognormal)
  3  + capacity 6 (true 8)
  In p01n the collector keeps a distribution family that the documents name until a report contradicts it.
p01s (stack_prompts/level<n>.md):
  1  Server 2 threshold 5 (true 3)
  2  + Server 2 takes the customer who joined most recently (true: the one who waited longest)
  3  + capacity 7 (true 8)
Arms (same collector, builder, documents, data and model; only the checker differs):
  replay : arm A. Our test: step replay + subtrace-conditional tests
  review : arm B. One LLM reviewer that sees documents, description, code, real data with the event log and
           the simulator's own event log. It may run its own code; it does not get our test or its reports.
One round: collector -> builder -> checker -> report to the collector. A pipeline stops when its own report
shows no problem (A: no mismatch and no Holm rejection; B: VERDICT: NO PROBLEM FOUND) or after MAX_ROUNDS.

Folders: C:/TwinAutoRuns/P01N_L<level>_<arm>_rep<k>/{collector,builder,reviewer}; results in
results/agent_runs_p01n/ (P01S and agent_runs_p01s for the first set). Costs are per turn (a resumed session reports a running total). Arm B is scored
with our test only after it has finished (command post), so the scoring adds nothing to its time.

Usage (from the TwinAuto folder):
  python -I experiments/method_p01_full/stack_experiment.py setup --level 2 --reps 1
  python -I experiments/method_p01_full/stack_experiment.py run --level 2 --arm review --rep 1
  python -I experiments/method_p01_full/stack_experiment.py batch --level 2 --reps 1 2 3
  python -I experiments/method_p01_full/stack_experiment.py post --level 2 --arm review --rep 1
  python -I experiments/method_p01_full/stack_experiment.py usage          # time and token tables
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
TEST = RUNS / 'P01F_test'
SET = sys.argv[sys.argv.index('--set') + 1] if '--set' in sys.argv else 'p01n'
PREFIX = SET.upper()                       # P01N or P01S
OUT = PROJECT / 'results' / f'agent_runs_{SET}'
LEDGER = OUT / 'ledger.jsonl'
MODEL = 'claude-haiku-5-5'
MAX_ROUNDS = 8
COST_CAP = 10.0
TURN_TIMEOUT = 45 * 60
ARMS = ('replay', 'review')


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CE = _load('collector_experiment', HERE / 'collector_experiment.py')   # NOTE, messages, AE, MW, ia
AE, MW, ia = CE.AE, CE.MW, CE.ia

REVIEW_FIRST = ('Read CLAUDE.md and review round 1: description/round1.md, submission/round1/sim and '
                'model_log/round1.csv. Write reports/round1.md.')
REVIEW_NEXT = ('Round {k} is ready: description/round{k}.md, submission/round{k}/sim and model_log/round{k}.csv. '
               'Review it and write reports/round{k}.md.')
REVIEW_SECTION = """## Reading a validation report

Each report is written by an independent reviewer who looked at the documents, your description, the builder's code, the recorded data with the event log, and the simulator's own event log. It lists the problems found, each with what the simulator does, what the real system does, the evidence and what the rule should be, then what was checked and found correct, and ends with a verdict: `VERDICT: PROBLEMS FOUND` or `VERDICT: NO PROBLEM FOUND`.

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
    if SET == 'p01n':
        for old, new in [('and you may analyse the recorded arrival and service times to choose input-model families.',
                          'and you may analyse the recorded arrival and service times to choose input-model families '
                          'that the documents do not name. Where the documents name a distribution family, write that '
                          'family; change it only when a validation report contradicts it.'),
                         ('to choose candidate distribution families.',
                          'to choose candidate distribution families where the documents do not name one.')]:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
    if arm == 'replay':
        return text
    a = text.index('## Reading a validation report')
    b = text.index('## Talking with the decision maker')
    text = text[:a] + REVIEW_SECTION + text[b:]
    for old, new in [('When a report shows mismatches, look up its examples in `events.csv`.',
                      'When a report cites events, look them up in `events.csv`.'),
                     ('If a report shows no mismatch, no error and no rejected test, and nothing new',
                      'If a report finds no problem, and nothing new'),
                     ('If it shows any of these, do not end', 'If it finds a problem, do not end')]:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def interface_text():
    b = (HERE / 'builder_CLAUDE.md').read_text(encoding='utf8')
    a, z = b.index('## Data (days 1'), b.index('## How you will work')
    return '# Data, outputs and interface (from the builder\'s instructions)\n\n' + b[a:z]


def setup(level, reps, arms=ARMS):
    sys.path.insert(0, str(HERE))
    from export import export_data
    with open(PROJECT / 'problems' / 'P01_helpdesk' / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    prompt = (HERE / 'stack_prompts' / f'{"case" if SET == "p01n" else "level"}{level}.md').read_text(encoding='utf8')
    note = CE.NOTE
    if SET == 'p01n':
        old = 'If the data or a validation report clearly contradict what I wrote, follow the evidence.'
        assert note.count(old) == 1
        note = note.replace(old, 'If a validation report clearly contradicts what I wrote, follow the evidence.')
    for arm in arms:
        for rep in reps:
            r = root(level, arm, rep)
            if r.exists():
                raise SystemExit(f'{r} exists')
            for d in ('sim', 'tmp'):
                (r / 'builder' / d).mkdir(parents=True)
            export_data(data['repair'], r / 'builder' / 'data', events=True)
            (r / 'collector' / 'documents').mkdir(parents=True)
            (r / 'collector' / 'documents' / 'user_prompt.md').write_text(prompt, encoding='utf8')
            MW.make_collector(r, data, export_data)
            (r / 'collector' / 'documents' / 'decision_maker_note.md').write_text(note, encoding='utf8')
            for path, text in MW.instructions(r).items():
                if path.parent.name == 'builder':
                    path.write_text(text, encoding='utf8')
                elif path.parent.name == 'collector':
                    path.write_text(collector_text(text, arm), encoding='utf8')
            if arm == 'review':
                v = r / 'reviewer'
                for d in ('description', 'submission', 'model_log', 'reports', 'tmp'):
                    (v / d).mkdir(parents=True)
                shutil.copytree(r / 'collector' / 'documents', v / 'documents')
                export_data(data['repair'], v / 'data', events=True)
                (v / 'interface.md').write_text(interface_text(), encoding='utf8')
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
        if sid.exists():
            cmd += ['--resume', sid.read_text().strip()]
        cmd += ia.FLAGS + ['--model', MODEL]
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
            cost = total - before if total >= before else total
            tot.write_text(str(max(total, before)))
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

def model_log(snap, dst):
    """Event log of the submitted simulator: each period from its recorded start state, recorded inputs."""
    code = (
        "import json,sys,csv,importlib.util,os\n"
        "import numpy as np\n"
        "sim_dir,data,dst=sys.argv[1:4]\n"
        "os.chdir(os.path.dirname(sim_dir)); sys.path.insert(0,sim_dir)\n"
        "s=importlib.util.spec_from_file_location('m',os.path.join(sim_dir,'simulator.py')); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
        "rng=np.random.default_rng(1)\n"
        "w=csv.writer(open(dst,'w',newline='')); w.writerow(['day','period','time','event','customer','server'])\n"
        "for l in open(data,encoding='utf8'):\n"
        "    r=json.loads(l)\n"
        "    o=m.simulate_period(r['state'],r['period'],{'arrivals':r['arrivals'],'service':r['service']},rng,record=True)\n"
        "    for t,e,c,sv in o['events']: w.writerow([r['day'],r['period'],round(float(t),6),e,c,'' if sv is None else sv])\n")
    p = subprocess.run([sys.executable, '-I', '-c', code, str(snap / 'sim'),
                        str(snap / 'data_history.jsonl'), str(dst)], capture_output=True, text=True, encoding='utf8',
                       timeout=600)
    if p.returncode:
        dst.write_text('The simulator could not be run:\n' + p.stderr[-2000:], encoding='utf8')
    return p.returncode == 0


def description_of(builder_claude):
    t = builder_claude.read_text(encoding='utf8')
    a = t.index('## System description')
    b = t.index('\n## ', a + 5)
    return t[a:b].strip() + '\n'


def check_replay(key, k, snap):
    level, arm, rep = key
    try:
        md, s = AE.score(f'{PREFIX[-1]}{level}_{arm}', rep, k, snap)
    except Exception as e:
        md, s = (f'## Validation results (round{k})\n\nThe test could not run the simulator:\n\n```\n{e}\n```\n',
                 {'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-1000:]})
    md = AE.deliverable(md.replace(f'P01F_{PREFIX[-1]}{level}_{arm}_rep{rep}_round{k}', f'round{k}'), 'replay')
    return md, bool(s['passed']), {'score': s}


def check_review(key, k, snap):
    v = root(*key) / 'reviewer'
    shutil.copytree(snap / 'sim', v / 'submission' / f'round{k}' / 'sim', dirs_exist_ok=True)
    (v / 'description' / f'round{k}.md').write_text(description_of(root(*key) / 'builder' / 'CLAUDE.md'), encoding='utf8')
    shutil.copy(v / 'data' / 'history.jsonl', snap / 'data_history.jsonl')
    ok = model_log(snap, v / 'model_log' / f'round{k}.csv')
    a = agent(key, 'reviewer', k, REVIEW_FIRST if k == 1 else REVIEW_NEXT.format(k=k))
    rep = v / 'reports' / f'round{k}.md'
    reply = (out_dir(*key) / f'reviewer_reply_round{k}.md').read_text(encoding='utf8')
    md = rep.read_text(encoding='utf8') if rep.exists() else reply
    verdicts = re.findall(r'VERDICT:\s*(NO PROBLEM FOUND|PROBLEMS FOUND)', md) or \
        re.findall(r'VERDICT:\s*(NO PROBLEM FOUND|PROBLEMS FOUND)', reply)
    verdict = verdicts[-1] if verdicts else None
    return md, verdict == 'NO PROBLEM FOUND', {'reviewer': a, 'verdict': verdict, 'model_log_ok': ok,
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
            rec['builder'] = agent(key, 'builder', k, CE.BUILDER_FIRST if k == 1 else CE.BUILDER_NEXT)
            snap = out_dir(*key) / f'round{k}'
            if (snap / 'sim').exists():
                shutil.rmtree(snap / 'sim')
            shutil.copytree(root(*key) / 'builder' / 'sim', snap / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
            log(key, f'round {k}: checker starts')
            t0 = time.time()
            md, clean, extra = (check_replay if arm == 'replay' else check_review)(key, k, snap)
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
                if arm == 'replay' else rec['verdict'])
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
                                          str(level), '--arm', arm, '--rep', str(rep), '--set', SET], cwd=PROJECT,
                                         stdin=subprocess.DEVNULL))
             for rep in reps for arm in ARMS]
    for _, _, p in procs:
        p.wait()
    print('batch finished; total spent $%.2f' % spent())


def post(level, arm, rep):
    """Score every round of arm B with our test (arm A is scored in the loop), and the final model held out."""
    key = (level, arm, rep)
    rounds = json.loads((out_dir(*key) / 'rounds.json').read_text())
    scores = []
    for rec in rounds:
        k = rec['round']
        if arm == 'replay':
            scores.append(rec['score'])
            continue
        try:
            scores.append(AE.score(f'{PREFIX[-1]}{level}_{arm}', rep, k, out_dir(*key) / f'round{k}')[1])
        except Exception as e:
            scores.append({'passed': False, 'mismatch_steps': None, 'rejections': None, 'error': str(e)[-800:]})
    res = {'scores': scores}
    k = rounds[-1]['round']
    snap = out_dir(*key) / f'round{k}'
    try:
        _, s = AE.score(f'{PREFIX[-1]}{level}_{arm}', rep, k, snap, split='certify')
        with open(TEST / 'data' / 'history.pkl', 'rb') as f:
            data = pickle.load(f)
        c = AE.ensemble_crps(snap, data['certify'])
        cref = AE.ensemble_crps(PROJECT / 'extension' / 'p01_runs' / 'correct', data['certify'])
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
            tag = f'P01F_{PREFIX[-1]}{base["level"]}_{base["arm"]}_rep{base["rep"]}_round{rec["round"]}'
            f = TEST / 'reports' / tag / 'report.json'
            if f.exists():
                r = json.loads(f.read_text(encoding='utf8'))
                tests.append({**base, 'round': rec['round'], 'in_loop': base['arm'] == 'replay',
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
    ap.add_argument('--set', choices=['p01n', 'p01s'], default='p01n')
    ap.add_argument('--level', type=int)
    ap.add_argument('--arm', choices=ARMS)
    ap.add_argument('--rep', type=int)
    ap.add_argument('--reps', type=int, nargs='+', default=[1, 2, 3])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.cmd == 'usage':
        usage()
    elif a.cmd == 'setup':
        setup(a.level, a.reps)
    elif a.cmd == 'run':
        run(a.level, a.arm, a.rep)
    elif a.cmd == 'batch':
        batch(a.level, a.reps)
    else:
        post(a.level, a.arm, a.rep)
