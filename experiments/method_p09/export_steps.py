"""Write what every agent did, step by step, as JSON.

  python -I experiments/method_p07/export_steps.py [results folder]

For each run folder: steps.json. Its `sequence` lists every actor in the order it ran (collector, builder, then our
test or the LLM reviewer, then the collector again), the test as a step of its own; agents have all their steps.
For all runs: files_summary.json, results.csv and results.md (tokens, cost, time and accuracy together).
Step fields: step, time, thinking_summary (the model's own summary as printed by Claude Code, or null), message
(text written before acting), tool, purpose, command (full tool input), files_read, files_written, result (full).
A file is 'direct' if a Read/Write/Edit/Grep/Glob call names it, 'inferred' if it is found in a shell command or in
a script the command runs. Listing a folder (ls, Glob) is not counted as reading files. No interpretation is added.
Run p07_experiment.py post and usage first.
"""
import csv
import json
import re
import sys
from collections import Counter, OrderedDict
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent.parent
EXT = r'(?:csv|jsonl|json|md|py|txt|pkl)'
PATH_RE = re.compile(r'(?:(?:[A-Za-z]:)?[\w./\\*~{}$-]*[/\\])?[\w.*{}$-]+\.' + EXT + r'\b')
WRITES = re.compile(r'(?:>>?|tee(?: -a)?)\s*["\']?([^\s"\'|;&<>]+)')
SKIP = {'EOF', 'np.array'}


def norm(p, root=None):
    p = p.replace('\\\\', '/').replace('\\', '/').strip('"\'')
    for a in ('collector', 'builder', 'reviewer'):
        k = f'/{a}/'
        if k in p and 'TwinAutoRuns' in p:
            return a + '/' + p.split(k, 1)[1]
    p = re.sub(r'^[.]/', '', p)
    if p.startswith('../'):
        return p[3:]
    if p.lstrip('/') in ('history.jsonl', 'events.csv'):      # named without its folder inside a script
        return 'data/' + p.lstrip('/')
    return p


class Scripts(dict):
    """Content of scripts the agent wrote: path -> text."""

    def note(self, path, text):
        self[norm(path).split('/')[-1]] = text


def heredocs(cmd):
    """(path, body) of cat > path << 'EOF' ... EOF"""
    return [(m[1], m[3]) for m in re.finditer(r'cat\s*>>?\s*["\']?([^\s"\'<]+)["\']?\s*<<-?\s*[\'"]?(\w+)[\'"]?\n(.*?)\n\2', cmd, re.S)]


def shell_files(cmd, scripts):
    body_docs = heredocs(cmd)
    for p, b in body_docs:
        scripts.note(p, b)
    shell = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?\n.*?\n\1\b", '', cmd, flags=re.S)           # without heredoc bodies
    shell = re.sub(r"-c\s+(\"(?:[^\"\\]|\\.)*\"|'[^']*')", '', shell, flags=re.S)          # inline programs
    shell = re.sub(r"'[^'\n]*'", "''", shell)                                             # awk and sed programs
    written = {norm(w) for w in WRITES.findall(shell) if PATH_RE.fullmatch(w)}
    written |= {norm(p) for p, _ in body_docs}
    read = []
    rest = cmd
    for _, b in body_docs:          # the body of a file being written is not a command
        rest = rest.replace(b, '')
    ls_only = re.match(r'^\s*(ls|find)\b[^|;&]*$', rest)
    if not ls_only:
        for p in PATH_RE.findall(rest):
            q = norm(p)
            if q not in written and q not in SKIP:
                read.append((q, 'inferred', None))
    # scripts that are run: the data files they mention
    for m in re.finditer(r'python[\w.]*\s+(?:-\w+\s+)*["\']?([^\s"\'|;&]+\.py)', rest):
        name = norm(m[1]).split('/')[-1]
        if name in scripts:
            for p in PATH_RE.findall(scripts[name]):
                q = norm(p)
                if q not in SKIP:
                    read.append((q, 'inferred', name))
    seen, out = set(), []
    for p, how, via in read:
        if p not in seen:
            seen.add(p)
            out.append({'path': p, 'how': how, **({'via_script': via} if via else {})})
    return out, sorted(written)


def tool_files(name, inp, scripts):
    if name == 'Read':
        return [{'path': norm(inp.get('file_path', '')), 'how': 'direct'}], []
    if name in ('Write', 'Edit', 'NotebookEdit'):
        if name == 'Write':
            scripts.note(inp.get('file_path', ''), inp.get('content', ''))
        elif inp.get('file_path', '').endswith('.py'):
            n = norm(inp['file_path']).split('/')[-1]
            if n in scripts:
                scripts[n] = scripts[n].replace(inp.get('old_string', ''), inp.get('new_string', ''))
        return [], [norm(inp.get('file_path', ''))]
    if name == 'Grep':
        return [{'path': norm(inp.get('path') or '.'), 'how': 'direct', 'search': inp.get('pattern')}], []
    if name == 'Glob':
        return [], []
    if name == 'Bash':
        return shell_files(inp.get('command', ''), scripts)
    return [], []


def result_text(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return '\n'.join(x.get('text', '') if isinstance(x, dict) else str(x) for x in c)
    return '' if c is None else str(c)


def agent_round(path, scripts):
    steps, think, text, pending, res = [], [], [], OrderedDict(), None
    for line in path.read_text(encoding='utf8', errors='replace').splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(e, dict):
            continue
        if e.get('type') == 'assistant':
            for c in e['message'].get('content', []):
                if c['type'] == 'thinking':
                    if c.get('thinking', '').strip():
                        think.append(c['thinking'].strip())
                elif c['type'] == 'text':
                    if c['text'].strip():
                        text.append(c['text'].strip())
                elif c['type'] == 'tool_use':
                    inp = c.get('input') or {}
                    r, w = tool_files(c['name'], inp, scripts)
                    st = {'step': len(steps) + 1, 'time': e.get('timestamp'),
                          'thinking_summary': '\n\n'.join(think) or None, 'message': '\n\n'.join(text) or None,
                          'tool': c['name'], 'purpose': inp.get('description'),
                          'command': inp.get('command') if c['name'] == 'Bash' else inp,
                          'files_read': r, 'files_written': w, 'result': None, 'error': False}
                    think, text = [], []
                    steps.append(st)
                    pending[c['id']] = st
        elif e.get('type') == 'user' and isinstance(e['message'].get('content'), list):
            for c in e['message']['content']:
                if c.get('type') == 'tool_result' and c.get('tool_use_id') in pending:
                    st = pending.pop(c['tool_use_id'])
                    st['result'] = result_text(c.get('content'))
                    st['error'] = bool(c.get('is_error'))
        elif e.get('type') == 'result':
            res = e
    if think or text:
        steps.append({'step': len(steps) + 1, 'time': None, 'thinking_summary': '\n\n'.join(think) or None,
                      'message': '\n\n'.join(text) or None, 'tool': None, 'purpose': 'final message', 'command': None,
                      'files_read': [], 'files_written': [], 'result': None, 'error': False})
    u = (res or {}).get('usage') or {}
    return {'transcript': path.name, 'thinking_tokens': (u.get('output_tokens_details') or {}).get('thinking_tokens'),
            'output_tokens': u.get('output_tokens'), 'seconds': round(((res or {}).get('duration_ms') or 0) / 1000, 1),
            'n_steps': len(steps), 'n_with_thinking_summary': sum(bool(s['thinking_summary']) for s in steps),
            'steps': steps}


USAGE = ('input_tokens', 'output_tokens', 'thinking_tokens', 'cache_read_tokens', 'cache_write_tokens', 'cost_usd',
         'wall_s', 'api_calls', 'tool_calls')


def num(v):
    return float(v) if v not in (None, '') else 0.0


def load_usage(out):
    """(pipeline, agent, round) -> usage of that agent turn (all tries together)."""
    u = {}
    f = out / 'usage_turns.csv'
    for r in csv.DictReader(open(f, encoding='utf8')) if f.exists() else []:
        e = u.setdefault((r['pipeline'], r['agent'], int(r['round'])), dict.fromkeys(USAGE, 0.0))
        for k in USAGE:
            e[k] += num(r[k])
    return {k: {a: round(b, 6) for a, b in e.items()} for k, e in u.items()}


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if t else None


def run_folder(d, usage):
    meta = json.loads((d / 'meta.json').read_text()) if (d / 'meta.json').exists() else {}
    rounds = json.loads((d / 'rounds.json').read_text()) if (d / 'rounds.json').exists() else []
    arm_a = '_replay' in d.name
    directed = '_replay2_' in d.name
    scripts = {w: Scripts() for w in ('collector', 'builder', 'reviewer')}
    seq, n = [], 0

    def add(**e):
        seq.append({'seq': len(seq) + 1, **e})

    def add_agent(who, n):
        fs = sorted(d.glob(f'{who}_transcript_round{n}*.jsonl'))
        if not fs:
            return
        a = agent_round(fs[-1], scripts[who])
        t = [x['time'] for x in a['steps'] if x['time']]
        what = {'collector': 'writes the description' if n == 1 else 'reads the report, diagnoses, edits the description',
                'builder': 'builds the model from the description',
                'reviewer': 'LLM reviewer: compares the data with the results of the model'}[who]
        files = OrderedDict((f['path'], 1) for x in a['steps'] for f in x['files_read'])
        add(round=n, actor=who, kind='agent', what=what, start=t[0] if t else None, end=t[-1] if t else None,
            usage=usage.get((d.name, who, n)), attempts=len(fs), files_opened_in_order=list(files),
            n_steps=a['n_steps'], steps=a['steps'])

    while True:
        n += 1
        if not list(d.glob(f'collector_transcript_round{n}*.jsonl')):
            break
        add_agent('collector', n)
        add_agent('builder', n)
        rec = rounds[n - 1] if n <= len(rounds) else {}
        rep = d / f'report_round{n}.md'
        report = rep.read_text(encoding='utf8') if rep.exists() else None
        if arm_a:
            sc = rec.get('score', {})
            add(round=n, actor='test', kind='program (not an LLM, no tokens)',
                what='our test: step replay of the logic, then subtrace-conditional output tests'
                     + (', then input streams checked directly' if directed else ''),
                start=iso(rec.get('checker_start')), end=iso(rec.get('checker_end')), seconds=rec.get('checker_seconds'),
                files_read=['builder sim/ (copy)', 'days 1-15: recorded states, inputs, event log, outputs'],
                result={'mismatch_steps': sc.get('mismatch_steps'), 'mismatches_by_component': sc.get('replay_counts'),
                        'output_tests_rejected_of_12': sc.get('rejections'),
                        'input_streams_rejected': sc.get('input_streams_rejected'), 'clean': rec.get('report_clean')},
                report_sent_to_collector=report)
        else:
            fr = rec.get('free_runs') or {}
            add(round=n, actor='free runs', kind='program (not an LLM, no tokens)',
                what='runs the model on its own (10 x 15 days) and writes its event logs and outputs for the reviewer',
                start=iso(fr.get('start')), end=iso(fr.get('end')),
                seconds=round(fr['end'] - fr['start'], 1) if fr else None, result={'ran': fr.get('ok')})
            add_agent('reviewer', n)
            if seq[-1]['actor'] == 'reviewer':
                seq[-1].update(verdict=rec.get('verdict'), report_sent_to_collector=report)
    out = {'scenario': d.name, 'approach': ('A2: our framework, directed correction (step replay + subtrace-conditional '
                                            'tests + input streams checked directly)') if directed else
           'A: our framework (step replay + subtrace-conditional tests)' if arm_a else 'B: LLM review', 'model': meta.get('model'), 'status': meta.get('status'),
           'minutes': round((meta['end'] - meta['start']) / 60, 1) if 'end' in meta else None,
           'order': ' -> '.join(f"{e['actor']}{e['round']}" for e in seq),
           'note': 'thinking_summary is a summary produced by the model provider, not the raw thinking. File lists from '
                   'shell commands and scripts are inferred from their text.', 'sequence': seq}
    (d / 'steps.json').write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding='utf8')
    return out


def files_summary(outs):
    s = {}
    for o in outs:
        per = {}
        for a in o['sequence']:
            if a['kind'] != 'agent':
                continue
            who = a['actor']
            e = per.setdefault(who, {'opened': Counter(), 'first': OrderedDict(), 'written': Counter(), 'tools': Counter(),
                                     'how': {}})
            for st in a['steps']:
                if st['tool']:
                    e['tools'][st['tool']] += 1
                for f in st['files_read']:
                    q = f['path'].removeprefix(who + '/')
                    e['opened'][q] += 1
                    e['how'].setdefault(q, set()).add(f['how'])
                    e['first'].setdefault(q, f"round {a['round']} step {st['step']}")
                for q in st['files_written']:
                    e['written'][q.removeprefix(who + '/')] += 1
        s[o['scenario']] = {'order': o['order'], **{who: {
            'tools': dict(e['tools']),
            'files_opened_in_order': [{'path': q, 'first': w, 'times': e['opened'][q], 'how': sorted(e['how'][q])}
                                      for q, w in e['first'].items()],
            'files_written': dict(e['written'])} for who, e in per.items()}}
    return s


def results(out, outs):
    """results.csv (one row per step of the sequence: usage, time, accuracy of the model after it) and results.md."""
    fields = ['run', 'arm', 'seq', 'round', 'actor', *USAGE, 'logic_mismatches', 'output_tests_rejected', 'own_verdict']
    rows, md = [], '# P09 case 1: usage and accuracy\n\nAccuracy is scored the same way for both arms (step replay and the ' \
        '12 subtrace-conditional output tests); arm B never sees it.\n'
    tot = {}
    for o in outs:
        d = out / o['scenario']
        post = json.loads((d / 'post.json').read_text()) if (d / 'post.json').exists() else {}
        arm = o['approach'].split(':')[0]
        for e in o['sequence']:
            u = e.get('usage') or ({'wall_s': e.get('seconds')} if e.get('seconds') else {})
            r = {'run': o['scenario'], 'arm': arm, 'seq': e['seq'], 'round': e['round'], 'actor': e['actor'], **u}
            if e['actor'] in ('test', 'reviewer'):
                sc = (post.get('scores') or [{}] * 99)[e['round'] - 1]
                r.update(logic_mismatches=sc.get('mismatch_steps'), output_tests_rejected=sc.get('rejections'),
                         own_verdict=e.get('verdict') or ('clean' if (e.get('result') or {}).get('clean') else 'problems'))
            rows.append(r)
        mine = [r for r in rows if r['run'] == o['scenario']]
        tot[o['scenario']] = {'rounds': max(r['round'] for r in mine), 'minutes': o['minutes'],
                    **{k: sum(num(r.get(k)) for r in mine) for k in USAGE},
                    'mismatches': [x.get('mismatch_steps') for x in post.get('scores', [])],
                    'rejected': [x.get('rejections') for x in post.get('scores', [])],
                    'h_mis': (post.get('heldout') or {}).get('mismatch_steps'),
                    'h_rej': (post.get('heldout') or {}).get('rejections'), 'crps': post.get('crps_ratio')}
    with open(out / 'results.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)
    names = sorted(tot)

    def fmt(v):
        if isinstance(v, float):
            return f'{v:,.0f}' if abs(v) >= 100 or v == int(v) else f'{v:.4f}'
        if isinstance(v, list):
            return ', '.join(f'{x:.3f}' if isinstance(x, float) else str(x) for x in v)
        return str(v)
    md += ('\n| | ' + ' | '.join(('A2 run ' if '_replay2_' in n else 'A run ' if '_replay_' in n else 'B run ')
                                 + n.rsplit('rep', 1)[1] for n in names)
           + ' |\n|' + '---|' * (len(names) + 1) + '\n')
    for k, lab in [('rounds', 'Rounds'), ('minutes', 'Total time (min)'), ('input_tokens', 'Input tokens (not cached)'),
                   ('output_tokens', 'Output tokens'), ('thinking_tokens', 'of which thinking'),
                   ('cache_read_tokens', 'Cache-read tokens'), ('cache_write_tokens', 'Cache-write tokens'),
                   ('cost_usd', 'Cost ($)'), ('api_calls', 'API calls'), ('tool_calls', 'Tool calls'),
                   ('mismatches', 'Logic mismatches by round (days 1-15)'),
                   ('rejected', 'Output tests rejected by round (of 12)'), ('h_mis', 'Held-out logic mismatches'),
                   ('h_rej', 'Held-out output tests rejected (of 12)'), ('crps', 'Held-out CRPS / true model (y1 to y4)')]:
        md += f'| {lab} | ' + ' | '.join(fmt(tot[n].get(k)) for n in names) + ' |\n'
    md += '\n## Every step of the sequence\n\n| Arm | Run | Seq | Round | Actor | Input | Output | Cache read | Cache write | ' \
          'Cost ($) | Time (s) | Tool calls | Logic mismatches | Tests rejected | Verdict |\n|' + '---|' * 15 + '\n'
    for r in rows:
        g = lambda k, f='{:,.0f}': f.format(num(r[k])) if r.get(k) not in (None, '') else ''
        md += (f"| {r['arm']} | {r['run'].rsplit('rep', 1)[1]} | {r['seq']} | {r['round']} | {r['actor']} | {g('input_tokens')} | {g('output_tokens')} | "
               f"{g('cache_read_tokens')} | {g('cache_write_tokens')} | {g('cost_usd', '{:.4f}')} | {g('wall_s', '{:.1f}')} | "
               f"{g('tool_calls')} | {g('logic_mismatches')} | {g('output_tests_rejected')} | {r.get('own_verdict') or ''} |\n")
    (out / 'results.md').write_text(md, encoding='utf8')
    return md


def main():
    sys.stdout.reconfigure(encoding='utf8')
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PROJECT / 'results' / 'agent_runs_p09'
    usage = load_usage(out)
    outs = [run_folder(d, usage) for d in sorted(out.glob('P0*_L*_rep*')) if d.is_dir()]
    (out / 'files_summary.json').write_text(json.dumps(files_summary(outs), indent=1, ensure_ascii=False), encoding='utf8')
    for o in outs:
        print(o['scenario'], o['order'])
    print(results(out, outs))


if __name__ == '__main__':
    main()
