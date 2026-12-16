"""Plant a problem's calculation error in the shared first model (comparison of 2026-12-11), as a plain edit with no
comment, and record it in the results folder (planted.json, the diff, round1/sim = the planted model).

    python -I common/plant.py <problem> <description> <file in sim/> <old text file> <new text file>
"""
import difflib
import json
import shutil
import sys
from pathlib import Path

p, desc, fname, old_f, new_f = sys.argv[1:6]
P = p.upper()
src = Path('C:/TwinAutoRuns') / f'{P}_L1_shared_rep0' / 'builder' / 'sim'
out = Path(__file__).resolve().parents[3] / 'results' / f'agent_runs_{p}' / f'{P}_L1_shared_rep0'
old, new = Path(old_f).read_text(encoding='utf8'), Path(new_f).read_text(encoding='utf8')
f = src / fname
text = f.read_text(encoding='utf8')
assert text.count(old) == 1, text.count(old)
planted = text.replace(old, new)
f.write_text(planted, encoding='utf8')
diff = ''.join(difflib.unified_diff(text.splitlines(True), planted.splitlines(True), f'a/{fname}', f'b/{fname}'))
(out / 'planted.diff').write_text(diff, encoding='utf8')
(out / 'planted.json').write_text(json.dumps({'problem': P, 'error': desc, 'file': fname}, indent=1))
if (out / 'round1').exists():
    shutil.rmtree(out / 'round1')
shutil.copytree(src, out / 'round1' / 'sim', ignore=shutil.ignore_patterns('__pycache__'))
print(diff)
