"""Generate the self-contained agent environments for P01 (3 description levels x 2 feedback arms).

Each folder holds only the prompt (TASK.md), days 1-15 of the history, and an empty sim/ folder.
Nothing that judges the model (engine, reference simulator, days 16-30) is copied in.

Usage (from the TwinAuto folder):
  python -I experiments/agent_env/make_envs.py --root C:/TwinAutoRuns --tag run1
"""
import argparse
import csv
import json
import math
import pickle
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = ROOT / 'problems' / 'P01_helpdesk' / 'data' / 'history.pkl'
LEVELS = ('clear', 'vague', 'wrong')
ARMS = ('feedback', 'nofeedback')


def sections(path):
    text = path.read_text(encoding='utf8')
    parts = re.split(r'<!-- (\w+) -->\n', text)
    return {parts[i].lower(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def _num(x):
    return None if isinstance(x, float) and math.isnan(x) else x


def export_data(records, out):
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'history.jsonl', 'w', encoding='utf8') as f:
        for r in records:
            f.write(json.dumps({'day': r['day'] + 1, 'period': r['period'], 'state': r['state'],
                                'arrivals': r['arrivals'], 'service': r['service'],
                                'y1': _num(r['y'][0]), 'y2': r['y'][1], 'n_balk': r['n_balk']}) + '\n')
    with open(out / 'events.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['day', 'period', 'time', 'event', 'customer', 'server'])
        for r in records:
            for t, ev, cid, srv in r['log']:
                w.writerow([r['day'] + 1, r['period'], round(t, 6), ev, cid,
                            '' if srv is None else srv + 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default='C:/TwinAutoRuns')
    ap.add_argument('--tag', default='run1')
    a = ap.parse_args()
    with open(DATA, 'rb') as f:
        repair = pickle.load(f)['repair']  # days 1-15 only
    template = (HERE / 'task_template.md').read_text(encoding='utf8')
    desc, fb = sections(HERE / 'descriptions.md'), sections(HERE / 'feedback_paragraphs.md')
    made = []
    for level in LEVELS:
        for arm in ARMS:
            folder = Path(a.root) / f'P01_{level}_{arm}_{a.tag}'
            if folder.exists():
                raise SystemExit(f'{folder} already exists; use a new --tag')
            (folder / 'sim').mkdir(parents=True)
            export_data(repair, folder / 'data')
            task = (template.replace('{folder}', str(folder))
                    .replace('{description}', desc[level]).replace('{feedback}', fb[arm]))
            (folder / 'TASK.md').write_text(task, encoding='utf8')
            made.append(str(folder))
    print('\n'.join(made))


if __name__ == '__main__':
    main()
