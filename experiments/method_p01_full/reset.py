"""Reset the P01_full workspace to a blank start: delete every result, keep the setup.

Run from the workspace folder:
  python -I reset.py --dry-run    # list what would be deleted, change nothing
  python -I reset.py              # do it

Deleted (contents only; the folders stay):
  builder/sim, builder/tmp, builder/feedback
  test/reports, test/submissions, test/tmp
  The agents' Claude Code memory files for the builder, test and workspace folders
  (files inside ~/.claude/projects/<folder key>/memory/). Session transcripts are kept.
Never touched:
  every CLAUDE.md, all data/ folders, test/engine, test/run_test.py, test/config.json,
  test/CHANGELOG.md, true_model/, README.md and this file.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EMPTY = {'builder': ('sim', 'tmp', 'feedback'), 'test': ('reports', 'submissions', 'tmp')}


def folder_key(path):
    """Claude Code's project key for a folder: every non-alphanumeric character becomes '-'."""
    return re.sub(r'[^A-Za-z0-9]', '-', str(path))


def memory_dirs():
    projects = Path.home() / '.claude' / 'projects'
    if not projects.exists():
        return []
    wanted = {folder_key(ROOT).lower()} | {folder_key(ROOT / a).lower() for a in EMPTY}
    return [d / 'memory' for d in projects.iterdir()
            if d.is_dir() and d.name.lower() in wanted and (d / 'memory').exists()]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--keep-memory', action='store_true', help="do not clear the agents' memory files")
    a = ap.parse_args()
    act = 'Would delete' if a.dry_run else 'Deleted'
    lines = []
    for agent, subs in EMPTY.items():
        for sub in subs:
            d = ROOT / agent / sub
            if not d.exists():
                if not a.dry_run:
                    d.mkdir(parents=True)
                lines.append(f'{"Would create" if a.dry_run else "Created"} empty {agent}/{sub}/')
                continue
            for item in sorted(d.iterdir()):
                lines.append(f'{act} {agent}/{sub}/{item.name}' + ('/' if item.is_dir() else ''))
                if not a.dry_run:
                    shutil.rmtree(item) if item.is_dir() else item.unlink()
    if not a.keep_memory:
        for mem in memory_dirs():
            for f in sorted(mem.iterdir()):
                lines.append(f'{act} memory file {mem.parent.name}/memory/{f.name}')
                if not a.dry_run:
                    shutil.rmtree(f) if f.is_dir() else f.unlink()
    print(f'Workspace: {ROOT}')
    print('\n'.join(lines) if lines else 'Already blank: nothing to delete.')
    if a.dry_run:
        print('\nDry run: nothing was changed.')


if __name__ == '__main__':
    main()
