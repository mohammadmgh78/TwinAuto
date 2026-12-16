"""Check the planted errors of P06 without agents: step replay and the output-level tests for each simulator.

  python -I experiments/method_p06/check_errors.py build
  python -I experiments/method_p06/check_errors.py test [names]     # results in harness_runs/<name>/result.json
  python -I experiments/method_p06/check_errors.py show
"""
import importlib.util
import json
import pickle
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / 'harness_runs'
TEST = Path('C:/TwinAutoRuns/P06_test')
sys.path.insert(0, str(HERE))
SUITE = {
    'correct': {}, 'fixed5': {'fixed_cutoff': 5.0}, 'fixed35': {'fixed_cutoff': 3.5}, 'count_all': {'count_all': True},
    'premium_lifo': {'premium_lifo': True}, 'standard_lifo': {'standard_lifo': True}, 'top_agent': {'top_agent': True},
    'exp': {'exp_service': True},
    'case2': {'fixed_cutoff': 5.0, 'exp_service': True},
    'case3': {'fixed_cutoff': 5.0, 'exp_service': True, 'premium_lifo': True},
    'case3_cutoff_fixed': {'exp_service': True, 'premium_lifo': True},
}


def build():
    from export import export_data
    with open(TEST / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    export_data(data['repair'], RUNS / 'data', events=False)
    for name, cfg in SUITE.items():
        sim = RUNS / name / 'sim'
        shutil.rmtree(sim, ignore_errors=True)
        sim.mkdir(parents=True)
        shutil.copy(HERE / 'harness' / 'simulator.py', sim / 'simulator.py')
        shutil.copy(HERE / 'harness' / 'fit.py', sim / 'fit.py')
        (sim / 'config.json').write_text(json.dumps(cfg))
        spec = importlib.util.spec_from_file_location('f', sim / 'fit.py')
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        (sim / 'params.json').write_text(json.dumps(m.fit(RUNS / 'data')))
    print('built', len(SUITE))


def test(names):
    procs = []
    for i, n in enumerate(names):
        procs.append((n, subprocess.Popen([sys.executable, '-I', 'run_test.py', '--tag', f'harness_{n}', '--model',
                                           str(RUNS / n), '--R', '50', '--B', '50', '--overwrite'], cwd=TEST,
                                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)))
        if len(procs) == 6 or i == len(names) - 1:
            for name, p in procs:
                err = p.communicate()[1]
                f = TEST / 'reports' / f'harness_{name}' / 'report.json'
                if f.exists():
                    shutil.copy(f, RUNS / name / 'result.json')
                else:
                    print(name, 'FAILED', err[-600:])
            procs = []


def show():
    for n in SUITE:
        f = RUNS / n / 'result.json'
        if not f.exists():
            continue
        d = json.loads(f.read_text(encoding='utf8'))
        r = d.get('replay')
        st = d.get('subtrace')
        print(n.ljust(20), 'replay', {c: v[1] for c, v in r['counts'].items() if v[1]} if r else d.get('replay_error', '')[-300:],
              '| pair', r and r['pair'], r and round(r['pair_accuracy'], 3), '| rejected',
              sum(x['p_holm'] < .05 for x in st['rows']) if st else d.get('subtrace_error', '')[-400:], 'of',
              len(st['rows']) if st else '', '|', {k: {a: round(b, 2) for a, b in v.items()} for k, v in st['importance'].items()} if st else '',
              '| s', d.get('replay_seconds'), d.get('subtrace_seconds'))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    if sys.argv[1] == 'build':
        build()
    elif sys.argv[1] == 'test':
        test(sys.argv[2:] or list(SUITE))
    else:
        show()
