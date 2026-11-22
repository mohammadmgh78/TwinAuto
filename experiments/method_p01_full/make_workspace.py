"""Create the P01 full workspace (two agents: builder and test).

  <root>/builder/      writes the simulator in sim/ exactly as described; it records events and states
  <root>/test/         step replay of the logic, then subtrace-conditional tests; --deliver sends the
                       report to builder/feedback/
  <root>/true_model/   the true description, for the user only
  <root>/reset.py      resets the workspace in place

Usage (from the TwinAuto folder):
  python -I experiments/method_p01_full/make_workspace.py --root runs/P01_full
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='C:/A&M/ICML/TwinAuto/runs/P01_full')
    a = ap.parse_args()
    root = Path(a.root).resolve()  # absolute, since the paths are written into CLAUDE.md and config.json
    if root.exists():
        raise SystemExit(f'{root} already exists; choose another --root')
    builder, test = root / 'builder', root / 'test'
    sys.path.insert(0, str(HERE))
    from export import export_data

    with open(DATA, 'rb') as f:
        data = pickle.load(f)

    # ---- builder: days 1-15 with the event log
    for d in ('sim', 'tmp', 'feedback'):
        (builder / d).mkdir(parents=True)
    export_data(data['repair'], builder / 'data', events=True)
    (builder / 'CLAUDE.md').write_text(
        (HERE / 'builder_CLAUDE.md').read_text(encoding='utf8').replace('{folder}', str(builder)), encoding='utf8')

    # ---- test: engine copy (+ token replay), all 30 days, run_test.py; delivers to the builder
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
    (test / 'config.json').write_text(json.dumps({
        'problem': 'P01', 'builder_folder': str(builder), 'deliver_folder': str(builder / 'feedback'),
        'events': True}, indent=1), encoding='utf8')
    (test / 'CLAUDE.md').write_text((HERE / 'test_CLAUDE.md').read_text(encoding='utf8')
                                    .replace('{folder}', str(test)).replace('{builder}', str(builder)),
                                    encoding='utf8')
    (test / 'CHANGELOG.md').write_text('# Changes to the test engine\n\n(none yet)\n', encoding='utf8')

    # ---- workspace files: true model (user only), reset script, README
    (root / 'true_model').mkdir()
    shutil.copy(HERE / 'true_description.md', root / 'true_model' / 'true_description.md')
    shutil.copy(HERE / 'reset.py', root / 'reset.py')
    shutil.copy(HERE / 'README_workspace.md', root / 'README.md')
    print(f'builder: {builder}\ntest:    {test}')


if __name__ == '__main__':
    main()
