"""Create the P01 method workspace.

  <root>/collector/          talks with the decision maker; reads documents/ and the data; writes the
                             System description (logic + input models) in builder/CLAUDE.md
  <root>/builder/            builds the simulator in sim/ exactly as described, fits the parameters
  <root>/test/               validates the builder's sim/; --deliver sends the report to detector/reports/
  <root>/detector/           reads the reports and the data; sends its diagnosis to collector/from_detector/
  <root>/garbage_collector/  resets the workspace to a blank start (reset.py)
  <root>/true_model/         the true description, for the user only

Usage (from the TwinAuto folder):
  python -I experiments/method_p01/make_workspace.py --root runs/P01_method
  options: --prompt threshold5|clear|vague|wrong|<path to a .md file>   --no-events
"""
import argparse
import json
import pickle
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
DATA = PROJECT / 'problems' / 'P01_helpdesk' / 'data' / 'history.pkl'
DESCRIPTIONS = PROJECT / 'experiments' / 'agent_env' / 'descriptions.md'
ENGINE_FILES = ('stats.py', 'attribution.py', 'runner.py', 'uncertainty.py', 'joint.py')

EVENTS_LINE = ("  - `events.csv`: the event log, with columns `day, period, time, event, customer, server`. "
               "Events are `arrive`, `balk`, `start`, `depart`; `server` is 1 or 2 for `start` and `depart`. "
               "Customers already in the system at a period start have negative ids.")


def sections(path):
    parts = re.split(r'<!-- (\w+) -->\n', path.read_text(encoding='utf8'))
    return {parts[i].lower(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def user_prompt(name):
    p = Path(name)
    if p.suffix == '.md' and p.exists():
        return p.read_text(encoding='utf8').strip()
    if (HERE / 'prompts' / f'{name}.md').exists():
        return (HERE / 'prompts' / f'{name}.md').read_text(encoding='utf8').strip()
    return sections(DESCRIPTIONS)[name]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='C:/A&M/ICML/TwinAuto/runs/P01_method')
    ap.add_argument('--prompt', default='threshold5', help='threshold5, clear, vague, wrong, or a .md file')
    ap.add_argument('--no-events', action='store_true', help='do not give the detector the event log')
    a = ap.parse_args()
    root = Path(a.root).resolve()  # absolute, since the paths are written into CLAUDE.md and config.json
    if root.exists():
        raise SystemExit(f'{root} already exists; choose another --root')
    detector, builder, test = root / 'detector', root / 'builder', root / 'test'
    events = not a.no_events
    sys.path.insert(0, str(HERE))
    from export import export_data

    with open(DATA, 'rb') as f:
        data = pickle.load(f)

    # ---- builder: days 1-15 (with the event log by default); the collector writes its System description
    for d in ('sim', 'tmp', 'feedback'):
        (builder / d).mkdir(parents=True)
    export_data(data['repair'], builder / 'data', events=events)
    (builder / 'CLAUDE.md').write_text(
        (HERE / 'builder_CLAUDE.md').read_text(encoding='utf8').replace('{folder}', str(builder)), encoding='utf8')
    ev = EVENTS_LINE + '\n' if events else ''

    # ---- collector: the user's documents, days 1-15, notes from the detector
    collector = root / 'collector'
    for d in ('documents', 'spec', 'from_detector', 'tmp'):
        (collector / d).mkdir(parents=True)
    export_data(data['repair'], collector / 'data', events=events)
    (collector / 'documents' / 'user_prompt.md').write_text(user_prompt(a.prompt) + '\n', encoding='utf8')
    (collector / 'log.md').write_text('# Collector log\n', encoding='utf8')
    (collector / 'conversation.md').write_text('# Conversation with the decision maker\n', encoding='utf8')
    (collector / 'CLAUDE.md').write_text(
        (HERE / 'collector_CLAUDE.md').read_text(encoding='utf8')
        .replace('{folder}', str(collector)).replace('{builder_claude}', str(builder / 'CLAUDE.md'))
        .replace('{events_line}\n', ev), encoding='utf8')

    # ---- detector: days 1-15, reports from the test; writes to the collector's from_detector/
    for d in ('reports', 'notes', 'tmp'):
        (detector / d).mkdir(parents=True)
    export_data(data['repair'], detector / 'data', events=events)
    (detector / 'log.md').write_text('# Detector log\n', encoding='utf8')
    (detector / 'CLAUDE.md').write_text(
        (HERE / 'detector_CLAUDE.md').read_text(encoding='utf8')
        .replace('{folder}', str(detector)).replace('{builder_claude}', str(builder / 'CLAUDE.md'))
        .replace('{collector_inbox}', str(collector / 'from_detector'))
        .replace('{events_line}\n', ev), encoding='utf8')

    # ---- test: engine copy, all 30 days, run_test.py; delivers to the detector
    (test / 'engine').mkdir(parents=True)
    for d in ('data', 'submissions', 'reports', 'tmp'):
        (test / d).mkdir()
    for fn in ENGINE_FILES:
        shutil.copy(PROJECT / 'engine' / fn, test / 'engine' / fn)
    shutil.copy(HERE / 'export.py', test / 'engine' / 'export.py')
    (test / 'engine' / '__init__.py').write_text('', encoding='utf8')
    shutil.copy(HERE / 'run_test.py', test / 'run_test.py')
    with open(test / 'data' / 'history.pkl', 'wb') as f:
        pickle.dump({'repair': data['repair'], 'certify': data['certify']}, f)
    (test / 'config.json').write_text(json.dumps({
        'problem': 'P01', 'builder_folder': str(builder), 'deliver_folder': str(detector / 'reports'),
        'prompt': a.prompt, 'events': events}, indent=1), encoding='utf8')
    (test / 'CLAUDE.md').write_text((HERE / 'test_CLAUDE.md').read_text(encoding='utf8')
                                    .replace('{folder}', str(test)).replace('{builder}', str(builder))
                                    .replace('{detector}', str(detector)), encoding='utf8')
    (test / 'CHANGELOG.md').write_text('# Changes to the test engine\n\n(none yet)\n', encoding='utf8')

    # ---- garbage collector: resets the other three folders to a blank start (reset.py)
    gc = root / 'garbage_collector'
    gc.mkdir()
    shutil.copy(HERE / 'reset.py', gc / 'reset.py')
    (gc / 'CLAUDE.md').write_text((HERE / 'gc_CLAUDE.md').read_text(encoding='utf8').replace('{root}', str(root)),
                                  encoding='utf8')

    # ---- true model: the true description, for the user only (no agent reads it; reset.py leaves it alone)
    (root / 'true_model').mkdir()
    shutil.copy(HERE / 'true_description.md', root / 'true_model' / 'true_description.md')
    print(f'collector: {collector}\nbuilder:   {builder}\ntest:      {test}\ndetector:  {detector}\n'
          f'garbage collector: {gc}')


if __name__ == '__main__':
    main()
