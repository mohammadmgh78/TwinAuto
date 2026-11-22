"""Generate the P03 agent environments (3 description levels x 2 feedback arms).

Each folder holds only the prompt (TASK.md), days 1-15 of the history and an empty sim/ folder.

Usage (from the TwinAuto folder):
  python -I experiments/agent_env_p03/make_envs.py --root C:/TwinAutoRuns --tag run1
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

DATA = ROOT / 'problems' / 'P03_callcenter' / 'data' / 'history.pkl'
LEVELS = ('correct', 'vague', 'incorrect')
ARMS = ('feedback', 'nofeedback')


def sections(path):
    parts = re.split(r'<!-- (\w+) -->\n', path.read_text(encoding='utf8'))
    return {parts[i].lower(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='C:/TwinAutoRuns')
    ap.add_argument('--tag', default='run1')
    a = ap.parse_args()
    with open(DATA, 'rb') as f:
        repair = pickle.load(f)['repair']  # days 1-15 only
    template = (HERE / 'task_template.md').read_text(encoding='utf8')
    desc, fb = sections(HERE / 'descriptions.md'), sections(HERE / 'feedback_paragraphs.md')
    for level in LEVELS:
        for arm in ARMS:
            folder = Path(a.root) / f'P03_{level}_{arm}_{a.tag}'
            if folder.exists():
                raise SystemExit(f'{folder} already exists; use a new --tag')
            (folder / 'sim').mkdir(parents=True)
            (folder / 'tmp').mkdir()
            export_data('P03', repair, folder / 'data')
            (folder / 'TASK.md').write_text(template.replace('{folder}', str(folder))
                                            .replace('{description}', desc[level])
                                            .replace('{feedback}', fb[arm]), encoding='utf8')
            print(folder)


if __name__ == '__main__':
    main()
