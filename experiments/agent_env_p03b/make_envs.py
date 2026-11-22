"""Generate the P03b agent environments (2 description levels x 2 feedback arms).

Correct-prompt folders also get data/daily_cutoff.csv (the true daily cutoff theta for days 1-15).

Usage (from the TwinAuto folder):
  python -I experiments/agent_env_p03b/make_envs.py --root C:/TwinAutoRuns --tag run1
"""
import argparse
import csv
import pickle
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from experiments.agent_env.export import export_data  # noqa: E402

DATA = ROOT / 'problems' / 'P03b_callcenter' / 'data' / 'history.pkl'
LEVELS = ('correct', 'incorrect')
ARMS = ('feedback', 'nofeedback')
FIDELITY = ("- Build the model **exactly as the operations manager describes it**. The description is the "
            "specification: do not change, question or replace any rule or parameter it states, even if the data "
            "seem to disagree. Use the data only to estimate what the description leaves open (the arrival rates "
            "and the call-duration distribution). Do not use the data to infer or test the routing rule or the "
            "cutoff.\n")
FIDELITY_ADAPT = ("- Build your **first version exactly as the operations manager describes it**: do not use the data to "
                  "infer or test the routing rule or the cutoff before your first `READY FOR REVIEW`. Use the data only "
                  "to estimate what the description leaves open (the arrival rates and the call-duration distribution). "
                  "After that, follow the validation feedback as explained at the end of this file.\n")
CUTOFF_LINE = ("- `data/daily_cutoff.csv`: the supervisor's cutoff θ for each day, with columns "
               "`day, cutoff_minutes`.\n")


def sections(path):
    parts = re.split(r'<!-- (\w+) -->\n', path.read_text(encoding='utf8'))
    return {parts[i].lower(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='C:/TwinAutoRuns')
    ap.add_argument('--tag', default='run1')
    ap.add_argument('--levels', nargs='+', default=list(LEVELS), choices=LEVELS)
    ap.add_argument('--strict', action='store_true', help='tell the agent to implement the description as stated')
    ap.add_argument('--adapt', action='store_true',
                    help='first version as stated, then follow feedback until no test rejects (feedback arm only)')
    ap.add_argument('--arms', nargs='+', default=list(ARMS), choices=ARMS)
    a = ap.parse_args()
    with open(DATA, 'rb') as f:
        repair = pickle.load(f)['repair']  # days 1-15 only
    template = (HERE / 'task_template.md').read_text(encoding='utf8')
    desc, fb = sections(HERE / 'descriptions.md'), sections(HERE / 'feedback_paragraphs.md')
    for level in a.levels:
        for arm in a.arms:
            folder = Path(a.root) / f'P03b_{level}_{arm}_{a.tag}'
            if folder.exists():
                raise SystemExit(f'{folder} already exists; use a new --tag')
            (folder / 'sim').mkdir(parents=True)
            (folder / 'tmp').mkdir()
            export_data('P03b', repair, folder / 'data')
            if level == 'correct':
                days = sorted({(r['day'], r['theta_day']) for r in repair})
                with open(folder / 'data' / 'daily_cutoff.csv', 'w', newline='', encoding='utf8') as f:
                    w = csv.writer(f)
                    w.writerow(['day', 'cutoff_minutes'])
                    for d, th in days:
                        w.writerow([d + 1, round(th, 3)])
            (folder / 'TASK.md').write_text(
                template.replace('{folder}', str(folder)).replace('{description}', desc[level])
                .replace('{feedback}', fb['feedback_adapt' if a.adapt else arm]).replace('{extra_data}', CUTOFF_LINE if level == 'correct' else '')
                .replace('{fidelity}', FIDELITY_ADAPT if a.adapt else FIDELITY if a.strict else ''),
                encoding='utf8')
            print(folder)


if __name__ == '__main__':
    main()
