"""Run one modelling agent as an isolated headless Claude Code process.

Isolation (compared with subagents of the coordinating session):
- the process starts in the agent's own folder, so it gets no project memory or CLAUDE.md
  of the TwinAuto project (auto-memory is stored per working folder);
- a clean environment (no variables of the coordinating desktop session);
- no MCP servers (--strict-mcp-config), no web tools, no subagents.
The full stream (tool calls and results) is saved per round for the step logs.

Usage (from the TwinAuto folder):
  first round:  python -I engine/isolated_agent.py --folder C:/TwinAutoRuns/<run> --round 1
  later rounds: python -I engine/isolated_agent.py --folder C:/TwinAutoRuns/<run> --round 2 --message-file msg.md
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP_ENV = ('PATH', 'HOME', 'USERPROFILE', 'APPDATA', 'LOCALAPPDATA', 'SYSTEMROOT', 'SYSTEMDRIVE',
            'TEMP', 'TMP', 'USERNAME', 'COMSPEC', 'PATHEXT', 'WINDIR', 'PROGRAMFILES', 'PROGRAMDATA')
CLAUDE = shutil.which('claude') or 'claude'
FIRST = ("You are a simulation modeler working on a self-contained task. Your entire task is described "
         "in the file TASK.md in the current folder. Read it and follow it exactly.")
FLAGS = ['--strict-mcp-config', '--disable-slash-commands',
         '--disallowedTools', 'WebSearch', 'WebFetch', 'Agent', 'Task', 'ListAgents', 'SendMessage',
         'SendToProject', 'SendToProjectContext', 'Workflow', 'Skill', 'RemoteTrigger', 'PushNotification',
         'DesignSync', 'CronCreate', 'CronDelete', 'CronList', 'ScheduleWakeup', 'EnterWorktree',
         'ExitWorktree', 'ReportFindings', 'PowerShell',
         '--allowedTools', 'Bash', 'Read', 'Write', 'Edit', 'Glob', 'Grep',
         '--permission-mode', 'dontAsk', '--output-format', 'stream-json', '--verbose']


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser()
    ap.add_argument('--folder', required=True)
    ap.add_argument('--round', type=int, required=True)
    ap.add_argument('--message-file')
    ap.add_argument('--model', default='claude-opus-5-5')
    a = ap.parse_args()
    folder = Path(a.folder)
    out = ROOT / 'results' / 'agent_runs' / folder.name
    out.mkdir(parents=True, exist_ok=True)
    sid_file = out / 'session_id.txt'
    if a.round == 1:
        cmd = [CLAUDE, '-p', FIRST]
    else:
        msg = Path(a.message_file).read_text(encoding='utf8')
        cmd = [CLAUDE, '-p', msg, '--resume', sid_file.read_text().strip()]
    cmd += FLAGS + ['--model', a.model]
    env = {k: os.environ[k] for k in KEEP_ENV if k in os.environ}
    trans = out / f'transcript_round{a.round}.jsonl'
    with open(trans, 'w', encoding='utf8') as f:
        p = subprocess.run(cmd, cwd=folder, env=env, stdout=f, stderr=subprocess.STDOUT, text=True,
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
        sys.exit(f'no result (exit {p.returncode}); see {trans}')
    if a.round == 1:
        sid_file.write_text(final['session_id'])
    (out / f'reply_round{a.round}.md').write_text(final.get('result') or '', encoding='utf8')
    print(json.dumps({'is_error': final.get('is_error'), 'turns': final.get('num_turns'),
                      'cost_usd': final.get('total_cost_usd'), 'session': final.get('session_id')}))
    print((final.get('result') or '')[-1500:])


if __name__ == '__main__':
    main()
