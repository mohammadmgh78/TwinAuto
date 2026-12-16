"""The step replay on the model in sim/ (days 1-15): writes check/report.md and check/mismatches.csv.

  python check_logic.py
"""
import csv
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEST = Path(r'@TEST@')
TAG = '@TAG@'


def main():
    p = subprocess.run([sys.executable, '-I', 'run_test.py', '--tag', TAG, '--model', str(HERE), '--parts', 'replay',
                        '--full-state', '--overwrite'], cwd=TEST, capture_output=True, text=True, encoding='utf8')
    rep = TEST / 'reports' / TAG
    out = HERE / 'check'
    out.mkdir(exist_ok=True)
    if not (rep / 'report.md').exists():
        print('The step replay could not run:\n' + (p.stdout[-3000:] + p.stderr[-3000:]).replace(str(TEST), '<test>'))
        sys.exit(1)
    md = (rep / 'report.md').read_text(encoding='utf8')
    i = md.find('### ')
    md = (md[i:] if i >= 0 else md).replace('### Part 1. Logic: step replay', '### Step replay', 1)
    (out / 'report.md').write_text(md, encoding='utf8')
    n = 0
    with open(rep / 'replay_steps.csv', newline='', encoding='utf8') as f, \
            open(out / 'mismatches.csv', 'w', newline='', encoding='utf8') as g:
        r, w = csv.reader(f), csv.writer(g)
        w.writerow(next(r))
        for row in r:
            if row[5]:
                w.writerow(row)
                n += 1
    j = md.find('| Component')
    k = md.find('\n\n', j)
    print(md[j:k] if j >= 0 else md[:1500])
    print(f'\n{n} steps with a mismatch. Full report: check/report.md; every mismatching step: check/mismatches.csv')


if __name__ == '__main__':
    main()
