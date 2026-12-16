"""Create the P01 full workspace (three agents: collector, builder, test).

  <root>/collector/    talks with the decision maker, reads documents/ and the test reports in from_test/,
                       and writes the System description in builder/CLAUDE.md
  <root>/builder/      builds the simulator in sim/ exactly as described; it records events and states
  <root>/test/         step replay of the logic, then subtrace-conditional tests; --deliver sends the
                       report to collector/from_test/
  <root>/true_model/   the true description, for the user only
  <root>/reset.py      resets the workspace in place

Usage (from the TwinAuto folder):
  python -I experiments/method_p01_full/make_workspace.py --root runs/P01_full
  python -I experiments/method_p01_full/make_workspace.py --root runs/P01_full --update
      (existing workspace: add the collector and refresh the instruction files, the README, reset.py
       and the test's config; results already in the workspace are kept)
"""
import argparse
import json
import pickle
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
DATA = PROJECT / 'problems' / 'P01_helpdesk' / 'data' / 'history.pkl'
ENGINE_FILES = ('stats.py', 'attribution.py', 'runner.py', 'uncertainty.py', 'joint.py')
PROMPT = PROJECT / 'experiments' / 'method_p01' / 'prompts' / 'threshold5.md'


def instructions(root):
    collector, builder, test = root / 'collector', root / 'builder', root / 'test'
    return {
        builder / 'CLAUDE.md': (HERE / 'builder_CLAUDE.md').read_text(encoding='utf8').replace('{folder}', str(builder)),
        collector / 'CLAUDE.md': (HERE / 'collector_CLAUDE.md').read_text(encoding='utf8')
        .replace('{folder}', str(collector)).replace('{builder_claude}', str(builder / 'CLAUDE.md')),
        test / 'CLAUDE.md': (HERE / 'test_CLAUDE.md').read_text(encoding='utf8')
        .replace('{folder}', str(test)).replace('{builder}', str(builder)).replace('{collector}', str(collector)),
    }


def make_collector(root, data, export_data):
    collector = root / 'collector'
    for d in ('documents', 'spec', 'from_test', 'tmp'):
        (collector / d).mkdir(parents=True, exist_ok=True)
    export_data(data['repair'], collector / 'data', events=True)
    if not (collector / 'documents' / 'user_prompt.md').exists():
        shutil.copy(PROMPT, collector / 'documents' / 'user_prompt.md')
    for f, head in (('log.md', '# Collector log\n'), ('conversation.md', '# Conversation with the decision maker\n')):
        if not (collector / f).exists():
            (collector / f).write_text(head, encoding='utf8')


def common_files(root):
    test = root / 'test'
    (test / 'config.json').write_text(json.dumps({
        'problem': 'P01', 'builder_folder': str(root / 'builder'),
        'deliver_folder': str(root / 'collector' / 'from_test'), 'events': True}, indent=1), encoding='utf8')
    shutil.copy(HERE / 'reset.py', root / 'reset.py')
    shutil.copy(HERE / 'README_workspace.md', root / 'README.md')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='C:/A&M/ICML/TwinAuto/runs/P01_full')
    ap.add_argument('--update', action='store_true')
    a = ap.parse_args()
    root = Path(a.root).resolve()  # absolute, since the paths are written into CLAUDE.md and config.json
    sys.path.insert(0, str(HERE))
    from export import export_data
    with open(DATA, 'rb') as f:
        data = pickle.load(f)
    builder, test = root / 'builder', root / 'test'

    if a.update:
        if not root.exists():
            raise SystemExit(f'{root} does not exist')
        make_collector(root, data, export_data)
        (builder / 'feedback').exists() and not any((builder / 'feedback').iterdir()) and (builder / 'feedback').rmdir()
        for path, text in instructions(root).items():
            path.write_text(text, encoding='utf8')
        shutil.copy(HERE / 'run_test.py', test / 'run_test.py')
        common_files(root)
        print(f'updated {root}')
        return

    if root.exists():
        raise SystemExit(f'{root} already exists; use --update or choose another --root')
    for d in ('sim', 'tmp'):
        (builder / d).mkdir(parents=True)
    export_data(data['repair'], builder / 'data', events=True)
    make_collector(root, data, export_data)
    (test / 'engine').mkdir(parents=True)
    for d in ('data', 'submissions', 'reports', 'tmp'):
        (test / d).mkdir()
    for fn in ENGINE_FILES:
        shutil.copy(PROJECT / 'engine' / fn, test / 'engine' / fn)
    shutil.copy(HERE / 'export.py', test / 'engine' / 'export.py')
    shutil.copy(HERE / 'token_replay.py', test / 'engine' / 'token_replay.py')
    (test / 'engine' / '__init__.py').write_text('', encoding='utf8')
    shutil.copy(HERE / 'run_test.py', test / 'run_test.py')
    with open(test / 'data' / 'history.pkl', 'wb') as f:
        pickle.dump({'repair': data['repair'], 'certify': data['certify']}, f)
    (test / 'CHANGELOG.md').write_text('# Changes to the test engine\n\n(none yet)\n', encoding='utf8')
    for path, text in instructions(root).items():
        path.write_text(text, encoding='utf8')
    common_files(root)
    (root / 'true_model').mkdir()
    shutil.copy(HERE / 'true_description.md', root / 'true_model' / 'true_description.md')
    print(f'collector: {root / "collector"}\nbuilder:   {builder}\ntest:      {test}')


if __name__ == '__main__':
    main()
