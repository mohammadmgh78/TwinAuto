"""Build (or refresh) a problem's test folder, which the harness and the logic fixer's check_logic.py run the test in.

    python -I common/make_test_dir.py p10 [--runs C:/TwinAutoRuns]       -> C:/TwinAutoRuns/P10_test/

The folder holds:
  problem.py         problems/<p>/problem.py (the problem definition the test reads: stations, eligibility, outputs)
  data/history.pkl   problems/<p>/data/history.pkl (30 days; days 1-15 for the loop, 16-30 held out)
  run_test.py        common/run_test.py
  engine/            common/{attribution,export,netsim,replay,runner,stats,today}.py
  config.json        {"problem": "<P>", "events": true}
  reports/, submissions/   written by the test
Existing reports are kept; the code and data are overwritten, so the folder always matches the sources.
"""
import argparse
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ENGINE = ('attribution', 'export', 'netsim', 'replay', 'runner', 'stats', 'today')


def build(p, runs):
    t = Path(runs) / f'{p.upper()}_test'
    for d in ('data', 'engine', 'reports', 'submissions'):
        (t / d).mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / 'problems' / p / 'problem.py', t / 'problem.py')
    shutil.copy(ROOT / 'problems' / p / 'data' / 'history.pkl', t / 'data' / 'history.pkl')
    shutil.copy(HERE / 'run_test.py', t / 'run_test.py')
    (t / 'engine' / '__init__.py').write_text('', encoding='utf8')
    for m in ENGINE:
        shutil.copy(HERE / f'{m}.py', t / 'engine' / f'{m}.py')
    (t / 'config.json').write_text(json.dumps({'problem': p.upper(), 'events': True}), encoding='utf8')
    return t


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('problem', choices=['p08b', 'p09u', 'p10', 'p11', 'p12'])
    ap.add_argument('--runs', default='C:/TwinAutoRuns')
    a = ap.parse_args()
    print('ready', build(a.problem, a.runs))
