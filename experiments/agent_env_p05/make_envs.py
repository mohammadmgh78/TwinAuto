"""Generate the P05 agent environments: incorrect description x {feedback, nofeedback} x replicates.

Both arms may use all data (no 'implement as stated' rule); both are told the description may be
inaccurate. Only the feedback arm receives validation results.

Usage (from the TwinAuto folder):
  python -I experiments/agent_env_p04/make_envs.py --root C:/TwinAutoRuns --reps 3
"""
import argparse
import pickle
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from experiments.agent_env.export import export_data  # noqa: E402

DATA = ROOT / 'problems' / 'P05_callcenter' / 'data' / 'history.pkl'
ARMS = ('feedback', 'nofeedback')
CAVEAT = ("- The operations manager's description may be inaccurate or incomplete. The historical data are "
          "the ground truth: the model should reproduce the real system's behaviour.\n")


def sections(path):
    parts = re.split(r'<!-- (\w+) -->\n', path.read_text(encoding='utf8'))
    return {parts[i].lower(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='C:/TwinAutoRuns')
    ap.add_argument('--reps', type=int, default=3)
    a = ap.parse_args()
    with open(DATA, 'rb') as f:
        repair = pickle.load(f)['repair']  # days 1-15 only
    template = (HERE / 'task_template.md').read_text(encoding='utf8')
    desc, fb = sections(HERE / 'descriptions.md'), sections(HERE / 'feedback_paragraphs.md')
    for arm in ARMS:
        for k in range(1, a.reps + 1):
            folder = Path(a.root) / f'P05_incorrect_{arm}_rep{k}'
            if folder.exists():
                raise SystemExit(f'{folder} already exists')
            (folder / 'sim').mkdir(parents=True)
            (folder / 'tmp').mkdir()
            export_data('P05', repair, folder / 'data')
            (folder / 'TASK.md').write_text(
                template.replace('{folder}', str(folder)).replace('{description}', desc['incorrect'])
                .replace('{feedback}', fb[arm]).replace('{extra_data}', '').replace('{fidelity}', CAVEAT),
                encoding='utf8')
            print(folder)


if __name__ == '__main__':
    main()
