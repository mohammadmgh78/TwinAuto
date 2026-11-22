"""Drive one isolated agent through its rounds (at most 8).

After each reply:
  - snapshot the agent's sim/ (round_snapshot);
  - feedback arm: run the joint validation (3 seeds) and send round<k>.md;
  - no-feedback arm: send the neutral review prompt;
until the agent ends with FINAL or 8 rounds are used. Progress is appended to
results/agent_runs/<run>/loop.log.

Usage (from the TwinAuto folder):
  python -I engine/agent_loop.py --problem P05 --folder C:/TwinAutoRuns/<run> --arm feedback
"""
import argparse
import datetime
import os
import subprocess
import time
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = [sys.executable, '-I']
TAIL = "\n\nEnd your message as TASK.md instructs (READY FOR REVIEW or FINAL), and list the files you read."
NEUTRAL = "Please review your model and improve it if needed." + TAIL


def last_marker(text):
    for line in reversed([l.strip().strip('*`# ') for l in text.splitlines() if l.strip()]):
        if line.upper().startswith('FINAL'):
            return 'FINAL'
        if 'READY FOR REVIEW' in line.upper():
            return 'READY'
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--problem', required=True)
    ap.add_argument('--folder', required=True)
    ap.add_argument('--arm', required=True, choices=['feedback', 'nofeedback'])
    ap.add_argument('--start-round', type=int, default=1)
    ap.add_argument('--max-rounds', type=int, default=8)
    a = ap.parse_args()
    name = Path(a.folder).name
    out = ROOT / 'results' / 'agent_runs' / name
    out.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8')

    def log(msg):
        with open(out / 'loop.log', 'a', encoding='utf8') as f:
            f.write(f'{datetime.datetime.now():%Y-%m-%d %H:%M:%S} {msg}\n')

    def run(cmd):
        return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding='utf8')

    k = a.start_round
    while k <= a.max_rounds:
        cmd = PY + ['engine/isolated_agent.py', '--folder', a.folder, '--round', str(k)]
        if k > 1:
            cmd += ['--message-file', str(out / f'message_round{k}.md')]
        log(f'round {k}: agent started')
        started = time.time()
        p = run(cmd)
        reply_file = out / f'reply_round{k}.md'
        stale = reply_file.exists() and reply_file.stat().st_mtime < started
        reply = reply_file.read_text(encoding='utf8') if reply_file.exists() and not stale else ''
        if not reply.strip():
            log(f'round {k}: agent run failed (exit {p.returncode}): {(p.stdout + p.stderr)[-500:]}')
            sys.exit(1)
        mark = last_marker(reply)
        run(PY + ['engine/round_snapshot.py', '--problem', a.problem, '--folder', a.folder, '--round', str(k)])
        log(f'round {k}: agent replied, marker={mark}; {p.stdout.splitlines()[0] if p.stdout else ""}')
        if mark == 'FINAL':
            log('FINAL')
            return
        if k == a.max_rounds:
            log('round limit reached')
            return
        if a.arm == 'feedback':
            v = run(PY + ['engine/env_validate.py', '--problem', a.problem, '--folder', a.folder,
                          '--round', str(k), '--seeds', '3', '--joint'])
            md = out / f'round{k}.md'
            if v.returncode != 0 or not md.exists():
                log(f'round {k}: validation failed: {(v.stdout + v.stderr)[-800:]}')
                sys.exit(1)
            msg = md.read_text(encoding='utf8') + TAIL
            log(f'round {k}: validation sent')
        else:
            msg = NEUTRAL
        (out / f'message_round{k + 1}.md').write_text(msg, encoding='utf8')
        k += 1


if __name__ == '__main__':
    main()
