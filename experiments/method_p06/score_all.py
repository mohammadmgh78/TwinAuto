"""Score all P06 runs (post), six at a time, then write the usage tables."""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
E = [sys.executable, '-I', str(HERE / 'p06_experiment.py')]
jobs = [(l, a, r) for a in ('review', 'replay') for l in (1, 2, 3) for r in (1, 2, 3)]


def one(j):
    l, a, r = j
    return subprocess.run(E + ['post', '--level', str(l), '--arm', a, '--rep', str(r)], cwd=HERE.parent.parent,
                          capture_output=True, text=True, encoding='utf8').stdout.strip()


with ThreadPoolExecutor(6) as ex:
    for out in ex.map(one, jobs):
        print(out, flush=True)
print(subprocess.run(E + ['usage'], cwd=HERE.parent.parent, capture_output=True, text=True, encoding='utf8').stdout)
print('SCORED')
