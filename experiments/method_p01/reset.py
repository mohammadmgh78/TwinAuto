"""Reset the workspace to a blank start: delete every result, keep the setup.

Run from the garbage_collector folder:
  python -I reset.py --dry-run    # list what would be deleted or restored, change nothing
  python -I reset.py              # do it

Deleted (contents only; the folders stay):
  builder/sim, builder/tmp, builder/feedback
  collector/spec, collector/from_detector, collector/tmp
  detector/notes, detector/reports, detector/tmp
  test/reports, test/submissions, test/tmp
Reset:
  collector/log.md, collector/conversation.md, detector/log.md -> a heading only
  builder/CLAUDE.md: only the text of its "## System description" section is replaced by a
  placeholder, for the collector to fill. Every other line is kept as is.
  The agents' Claude Code memory files for the builder, collector, detector, test and parent
  folders (files inside ~/.claude/projects/<folder key>/memory/). Session transcripts are kept.
Never touched:
  every CLAUDE.md except that one section, collector/documents, all data/ folders, test/engine,
  test/run_test.py, test/config.json, test/CHANGELOG.md, true_model/, README.md, and this folder.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EMPTY = {
    'builder': ('sim', 'tmp', 'feedback'),
    'collector': ('spec', 'from_detector', 'tmp'),
    'detector': ('notes', 'reports', 'tmp'),
    'test': ('reports', 'submissions', 'tmp'),
}
RESET_FILES = {
    'collector/log.md': '# Collector log\n',
    'collector/conversation.md': '# Conversation with the decision maker\n',
    'detector/log.md': '# Detector log\n',
}
PLACEHOLDER = ('*Not written yet. The collector writes this section: the system logic and, under Input models, '
               'the distribution family for each stochastic component.*')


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


def read_raw(path):
    with open(path, encoding='utf8', newline='') as f:
        return f.read()


def write_raw(path, text):
    with open(path, 'w', encoding='utf8', newline='') as f:
        f.write(text)


def description_reset():
    """Return (new_text, changed) for builder/CLAUDE.md with the System description section
    replaced by the placeholder. Stops if the section cannot be found unambiguously."""
    text = read_raw(ROOT / 'builder' / 'CLAUDE.md')
    nl = '\r\n' if '\r\n' in text else '\n'  # keep the file's own line endings
    m = re.search(r'^## System description[ \t]*\r?\n(.*?)(?=^## )', text, flags=re.M | re.S)
    if m is None or len(re.findall(r'^## System description', text, flags=re.M)) != 1:
        raise SystemExit('builder/CLAUDE.md: could not find exactly one "## System description" section '
                         'followed by another "## " section. Nothing was changed.')
    new = text[:m.start(1)] + nl + PLACEHOLDER + nl + nl + text[m.end(1):]
    return new, new != text


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--keep-memory', action='store_true', help="do not clear the agents' memory files")
    a = ap.parse_args()
    act = 'Would' if a.dry_run else ''
    lines = []
    new, changed = description_reset()  # check first, so a malformed CLAUDE.md stops before anything is deleted

    for agent, subs in EMPTY.items():
        for sub in subs:
            d = ROOT / agent / sub
            if not d.exists():
                if not a.dry_run:
                    d.mkdir(parents=True)
                lines.append(f'{act + " create" if a.dry_run else "Created"} empty {agent}/{sub}/')
                continue
            for item in sorted(d.iterdir()):
                lines.append(f'{act + " delete" if a.dry_run else "Deleted"} {agent}/{sub}/{item.name}'
                             + ('/' if item.is_dir() else ''))
                if not a.dry_run:
                    shutil.rmtree(item) if item.is_dir() else item.unlink()

    for rel, text in RESET_FILES.items():
        f = ROOT / rel
        if not f.exists() or read_raw(f).replace('\r\n', '\n') != text:
            lines.append(f'{act + " reset" if a.dry_run else "Reset"} {rel}')
            if not a.dry_run:
                write_raw(f, text)

    if changed:
        lines.append(f'{act + " clear" if a.dry_run else "Cleared"} the System description in builder/CLAUDE.md '
                     '(placeholder for the collector)')
        if not a.dry_run:
            write_raw(ROOT / 'builder' / 'CLAUDE.md', new)

    if not a.keep_memory:
        for mem in memory_dirs():
            for f in sorted(mem.iterdir()):
                lines.append(f'{act + " delete" if a.dry_run else "Deleted"} memory file {mem.parent.name}/memory/{f.name}')
                if not a.dry_run:
                    shutil.rmtree(f) if f.is_dir() else f.unlink()

    print(f'Workspace: {ROOT}')
    print('\n'.join(lines) if lines else 'Already blank: nothing to delete or restore.')
    if a.dry_run:
        print('\nDry run: nothing was changed.')


if __name__ == '__main__':
    main()
