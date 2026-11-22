"""Write a readable step log for every agent run: what the agent did, in order.

Source: the subagent transcripts of the orchestrating session (one JSONL per agent). For each run
folder, writes results/agent_runs/<folder>/agent_steps.md with, in time order:
  * messages the agent received (task prompt, validation feedback, review requests);
  * each action: tool, the agent's own one-line purpose (Bash 'description'), the command or file,
    and the first lines of the result. File contents the agent wrote are NOT copied (path + size only);
  * the agent's messages (reports, READY FOR REVIEW / FINAL).
The model's internal reasoning is not stored in the transcripts (thinking blocks are empty), so it
cannot be included.

Usage (from the TwinAuto folder): python -I engine/agent_steps.py --src <subagents folder>
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / 'results' / 'agent_runs'
RESULT_CHARS = 400
CMD_CHARS = 600


def folder_of(text):
    i = text.find('TwinAutoRuns')
    if i < 0:
        return None
    m = re.match(r'TwinAutoRuns[^A-Za-z0-9]+([A-Za-z0-9_]+)', text[i:])
    return m.group(1) if m else None


def clip(s, n):
    s = s.strip()
    return s if len(s) <= n else s[:n] + f' … [{len(s) - n} more characters]'


def result_text(content):
    if isinstance(content, str):
        return content
    return '\n'.join(c.get('text', '') for c in content if isinstance(c, dict) and c.get('type') == 'text')


HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)\n\1\b", re.S)
INLINE = re.compile(r"(python[0-9.]*\s+(?:-\w+\s+)*-c\s+)([\"'])(.*?)\2", re.S)


def strip_code(cmd):
    """Replace heredoc bodies and inline python -c code with a line count (code is not copied)."""
    cmd = HEREDOC.sub(lambda m: f"<<{m.group(1)} [{m.group(2).count(chr(10)) + 1} lines of code not copied]", cmd)
    cmd = INLINE.sub(lambda m: m.group(1) + f"[{m.group(3).count(chr(10)) + 1} lines of inline code not copied]"
                     if m.group(3).count(chr(10)) > 2 else m.group(0), cmd)
    return cmd


def describe(tool, inp):
    if tool in ('Bash', 'PowerShell'):
        head = inp.get('description', '')
        return head, clip(strip_code(inp.get('command', '')), CMD_CHARS)
    if tool == 'Read':
        rng = ''
        if inp.get('offset') or inp.get('limit'):
            rng = f" (lines from {inp.get('offset', 1)}, limit {inp.get('limit', '-')})"
        return 'read file', inp.get('file_path', '') + rng
    if tool == 'Write':
        c = inp.get('content', '')
        return 'write file', f"{inp.get('file_path', '')} ({c.count(chr(10)) + 1} lines; content not copied)"
    if tool == 'Edit':
        return 'edit file', f"{inp.get('file_path', '')} (replaced {inp.get('old_string', '').count(chr(10)) + 1} lines " \
                            f"with {inp.get('new_string', '').count(chr(10)) + 1}; content not copied)"
    if tool in ('Glob', 'Grep'):
        return tool.lower(), f"pattern {inp.get('pattern', '')!r} in {inp.get('path', '.')}"
    if tool == 'SubagentHandback':
        return 'final report to orchestrator', None
    return tool, clip(json.dumps(inp)[:CMD_CHARS], CMD_CHARS)


def convert(path):
    rows = [json.loads(l) for l in open(path, encoding='utf8')]
    first = next((r for r in rows if r.get('type') == 'user' and isinstance(r['message'].get('content'), str)), None)
    folder = folder_of(first['message']['content']) if first else None
    if not folder:
        return None, None
    return folder, convert_rows(rows, folder, Path(path).name)


def headless_rows(run_dir):
    """Rows of an isolated headless run (engine/isolated_agent.py): the per-round stream-json
    transcripts, each preceded by the message the agent received in that round."""
    from engine.isolated_agent import FIRST
    rows = []
    for k in range(1, 50):
        tr = run_dir / f'transcript_round{k}.jsonl'
        if not tr.exists():
            break
        msg = FIRST if k == 1 else (run_dir / f'message_round{k}.md').read_text(encoding='utf8')
        rows.append({'type': 'user', 'message': {'content': msg}, 'timestamp': ''})
        for line in tr.read_text(encoding='utf8').splitlines():
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if d.get('type') in ('user', 'assistant') and 'message' in d:
                rows.append(d)
    return rows


def convert_rows(rows, folder, source):
    results, lines, step, t0 = {}, [], 0, None
    for r in rows:
        if r.get('type') == 'user' and isinstance(r['message'].get('content'), list):
            for c in r['message']['content']:
                if c.get('type') == 'tool_result':
                    results[c['tool_use_id']] = (result_text(c.get('content', '')), c.get('is_error', False))
    for r in rows:
        ts = r.get('timestamp', '')[:19].replace('T', ' ')
        t0 = t0 or ts
        if r.get('type') == 'user' and isinstance(r['message'].get('content'), str):
            txt = r['message']['content']
            if txt.lstrip().startswith('<system-reminder>'):
                continue
            if r.get('isMeta'):
                if 'coordinator sent a message' not in txt:
                    continue
                txt = txt.split(chr(10), 1)[1] if chr(10) in txt else txt
            lines += [f'\n---\n\n### {ts} — message to the agent\n', '```text', clip(txt, 6000), '```']
        elif r.get('type') == 'assistant':
            for c in r['message']['content']:
                if c['type'] == 'text' and c['text'].strip():
                    lines += [f'\n**{ts} — agent says:**\n', '> ' + c['text'].strip().replace('\n', '\n> ')]
                elif c['type'] == 'tool_use':
                    step += 1
                    what, detail = describe(c['name'], c.get('input', {}))
                    if c['name'] == 'SubagentHandback':
                        msg = c.get('input', {}).get('message', '')
                        lines += [f'\n**{ts} — step {step}: report to orchestrator**\n',
                                  '> ' + msg.strip().replace('\n', '\n> ')]
                        continue
                    lines.append(f'\n**{ts} — step {step}: {c["name"]}** — {what}')
                    if detail:
                        lines += ['```', detail, '```']
                    res, err = results.get(c['id'], ('', False))
                    if res.strip():
                        lines += [('Result (error):' if err else 'Result:'), '```text', clip(res, RESULT_CHARS), '```']
    head = [f'# Agent steps: {folder}\n',
            f'Transcript: `{source}`. Started {t0 or "-"}. Actions: {step}.\n',
            'Each step shows the tool, the agent\'s own stated purpose (for shell commands), the command or '
            'file, and the start of the result. File contents the agent wrote are not copied. The model\'s '
            'internal reasoning is not stored in the transcript, so it is not shown.\n']
    return '\n'.join(head + lines) + '\n'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', help='subagents folder of the coordinating session')
    ap.add_argument('--runs', nargs='*', default=[], help='run folder names of isolated headless agents')
    a = ap.parse_args()
    for name in a.runs:
        d = OUT / name
        (d / 'agent_steps.md').write_text(convert_rows(headless_rows(d), name, 'transcript_round*.jsonl'),
                                          encoding='utf8')
        print(name)
    if not a.src:
        return
    index = ['# Agent step logs\n', '| Run folder | Steps file |', '|---|---|']
    for p in sorted(Path(a.src).glob('agent-*.jsonl')):
        folder, md = convert(p)
        if not folder:
            continue
        d = OUT / folder
        d.mkdir(parents=True, exist_ok=True)
        (d / 'agent_steps.md').write_text(md, encoding='utf8')
        index.append(f'| {folder} | [agent_steps.md]({folder}/agent_steps.md) |')
        print(folder)
    (OUT / 'AGENT_STEPS_INDEX.md').write_text('\n'.join(sorted(index[:3]) and index) + '\n', encoding='utf8')


if __name__ == '__main__':
    main()
