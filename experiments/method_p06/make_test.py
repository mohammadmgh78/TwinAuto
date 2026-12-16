"""Build the P06 test: run_test.py (from the P01 one, three inputs) and C:/TwinAutoRuns/P06_test.

  python -I experiments/method_p06/make_test.py
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
P01 = PROJECT / 'experiments' / 'method_p01_full' / 'run_test.py'
TEST = Path('C:/TwinAutoRuns/P06_test')

s = P01.read_bytes().decode('utf8').replace('\r\n', '\n')


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a)
    s = s.replace(a, b)


rep("INPUTS = ('arrivals', 'service')\nLABELS = ('arrivals', 'service')\nFACTORS = ['Arrivals', 'Service', 'Logic']\n",
    "INPUTS = ('arrivals_premium', 'arrivals_standard', 'service')\n"
    "LABELS = ('Premium arrivals', 'Standard arrivals', 'service')\n"
    "FACTORS = ['Premium arrivals', 'Standard arrivals', 'Service', 'Logic']\n")
rep("    return [(0, 0), (0, 1), (1, 0)]  # full replay (1, 1) is not tested\n",
    "    import itertools\n    return [b for b in itertools.product((0, 1), repeat=3) if not all(b)]  # full replay is not tested\n")
rep('    full = (1, 1)  #', '    full = (1, 1, 1)  #')
a = s.index("        w.writerow(['day', 'period', 'time', 'in_system'")
b = s.index('    return summ\n', a)
s = s[:a] + """        w.writerow(['day', 'period', 'time', 'n_premium', 'n_standard', 'wait_premium', 'wait_standard',
                    'real_starts', 'model_starts', 'blame', 'detail'])
        for st in steps:
            w.writerow([st['day'], st['period'], st['time'], st['n_P'], st['n_S'], st['w_P'], st['w_S'],
                        st['real_start'], st.get('model_start'), '|'.join(st['blame']), st['detail']])
""" + s[b:]
rep("'Full replay (both inputs historical) is not tested.'", "'Full replay (all inputs historical) is not tested.'")
rep('"""Validation of the builder\'s P01 simulator', '"""Validation of the builder\'s P06 simulator')
(HERE / 'run_test.py').write_text(s, encoding='utf8')

TEST.mkdir(parents=True, exist_ok=True)
for d in ('reports', 'submissions', 'tmp', 'data'):
    (TEST / d).mkdir(exist_ok=True)
shutil.copytree(PROJECT / 'runs' / 'P01_full' / 'test' / 'engine', TEST / 'engine', dirs_exist_ok=True,
                ignore=shutil.ignore_patterns('__pycache__'))
shutil.copy(HERE / 'token_replay.py', TEST / 'engine' / 'token_replay.py')
shutil.copy(HERE / 'export.py', TEST / 'engine' / 'export.py')
shutil.copy(HERE / 'run_test.py', TEST / 'run_test.py')
shutil.copy(PROJECT / 'problems' / 'P06_aging' / 'data' / 'history.pkl', TEST / 'data' / 'history.pkl')
(TEST / 'config.json').write_text(json.dumps({'problem': 'P06', 'builder_folder': str(TEST / 'tmp'),
                                              'deliver_folder': str(TEST / 'tmp'), 'events': True}))
print('test ready in', TEST)
