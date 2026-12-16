"""The comparison: every run of our procedure ('twofix') and LLM review ('reviewc'), 3 reps each, on the given
problems, started from each problem's shared first model; then post (held-out scoring) and usage.

    python -I common/launch_compare.py p08b p09u p10 p11 p12 [arms=twofix] [reps=1,2,3] [par=5]
Each problem's runs must be set up first (experiment.py setup --problem <p> --arms twofix reviewc --reps 1 2 3).
At most MAX_PAR pipelines run at once: the joint test uses 3 processes, and 12 at once ran out of memory
(2026-12-12), so the default is 5.
"""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = str(HERE / 'experiment.py')
PROBS = [a for a in sys.argv[1:] if '=' not in a]
ARM_LIST = next((a.split('=', 1)[1].split(',') for a in sys.argv[1:] if a.startswith('arms=')), ['twofix', 'reviewc'])
REPS = next(([int(x) for x in a.split('=', 1)[1].split(',')] for a in sys.argv[1:] if a.startswith('reps=')), [1, 2, 3])
MAX_PAR = next((int(a.split('=', 1)[1]) for a in sys.argv[1:] if a.startswith('par=')), 5)
JOBS = [(p, arm, rep) for rep in REPS for p in PROBS for arm in ARM_LIST]


def go(cmd):
    return subprocess.run([sys.executable, '-I', EXP] + cmd, cwd=HERE.parent, stdin=subprocess.DEVNULL).returncode


def one(j):
    p, arm, rep = j
    time.sleep(JOBS.index(j) % MAX_PAR * 15)          # stagger the starts
    go(['run', '--problem', p, '--arm', arm, '--rep', str(rep)])
    go(['post', '--problem', p, '--arm', arm, '--rep', str(rep)])
    print('done', p, arm, rep, time.strftime('%H:%M:%S'), flush=True)


with ThreadPoolExecutor(max_workers=MAX_PAR) as ex:
    list(ex.map(one, JOBS))
for p in PROBS:
    go(['usage', '--problem', p])
print('all finished', time.strftime('%H:%M:%S'), flush=True)
