"""Derive the P07 files from the P06 ones (same design; the cutoff depends on the recent service starts).

P07 true rule: a Standard customer goes first after waiting max(1, 5 - 0.8 k) minutes, k = Premium service starts
since the last Standard service start (since the start of the day if there is none). Documents: 5 minutes.
The state carries 'recent': the last 10 service starts (time, type), oldest first. P06 is not touched.

  python -I experiments/method_p07/build_from_p06.py      # simulator, export, fit, replay, test script, history script
"""
raise SystemExit('superseded: the P07 files are now edited directly')

import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
P06 = HERE.parent / 'method_p06'
PROJECT = HERE.parent.parent
TEST = Path('C:/TwinAutoRuns/P07_test')


class T:
    def __init__(self, p):
        self.s = p.read_bytes().decode('utf8').replace('\r\n', '\n')

    def rep(self, a, b, n=1):
        assert self.s.count(a) == n, (self.s.count(a), a[:120])
        self.s = self.s.replace(a, b)

    def save(self, p):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.s, encoding='utf8')


SIM_DOC = '''"""P07 harness simulator (written by us, not by an agent): two customer types, cutoff with memory.

Reads config.json next to this file at import. With an empty config it is the true system: as P06, but a free agent
takes the longest-waiting Standard customer first if it has waited at least
    max(FLOOR, BASE - SLOPE * k),  k = Premium starts since the last Standard start (start of day if none).
Every service start counts, whether the customer waited or not.
Config keys (all optional), one per planted error:
  fixed_cutoff   the cutoff is this constant
  by_queue       the cutoff falls with the number of Standard waiting instead (the P06 rule)
  premium_lifo, top_agent, exp_service   as in P06
"""'''

CUTOFF = """    def cutoff():
        if 'fixed_cutoff' in CFG:
            return CFG['fixed_cutoff']
        if CFG.get('by_queue'):
            return max(FLOOR, BASE - 0.5 * sum(c['cls'] == 'S' for c in queue))
        k = 0
        for _, cls in reversed(recent):
            if cls == 'S':
                break
            k += 1
        return max(FLOOR, BASE - SLOPE * k)

"""

FEATURES = """            'w_S': 'longest Standard wait (min)',
            'since_P': 'starts since the last Premium start', 'since_S': 'starts since the last Standard start',
            'time_P': 'time since the last Premium start (min)', 'time_S': 'time since the last Standard start (min)',
            'last': 'type of the last start (0 = none, 1 = Premium, 2 = Standard)',
            'p3': 'Premium among the last 3 starts', 'p5': 'Premium among the last 5 starts'}
DISCRETE = ('n_P', 'n_S', 'since_P', 'since_S', 'last', 'p3', 'p5')
KEEP = 10


def history_features(recent, t):
    out = {}
    for x in 'PS':
        i = next((k for k, (_, c) in enumerate(reversed(recent)) if c == x), None)
        out['since_' + x] = len(recent) if i is None else i
        out['time_' + x] = None if i is None else t - recent[-1 - i][0]
    out['last'] = 0 if not recent else (1 if recent[-1][1] == 'P' else 2)
    for n in (3, 5):
        out[f'p{n}'] = sum(c == 'P' for _, c in recent[-n:])
    return out
"""

RECENT_CHECK = """                elif [r['cls'] for r in ms.get('recent') or []] != [r['cls'] for r in nxt['recent']] or \\
                        any(abs(a['t'] - b['t']) > 1e-4 for a, b in zip(ms['recent'], nxt['recent'])):
                    res['blame'].append('bookkeeping')
                    res['detail'] += (f"state at {t_next:.3f}: recent starts, real "
                                      f"{[(round(r['t'], 3), r['cls']) for r in nxt['recent']]}, model "
                                      f"{[(round(r['t'], 3), r['cls']) for r in ms.get('recent') or []]}; ")
                else:
                    for j in range(N):
                        a, b = nxt['servers'][j]"""

SUITE = """SUITE = {
    'correct': {}, 'case1': {'fixed_cutoff': 5.0}, 'fixed35': {'fixed_cutoff': 3.5}, 'by_queue': {'by_queue': True},
    'premium_lifo': {'premium_lifo': True},
}


"""


def build():
    t = T(P06 / 'harness' / 'simulator.py')
    t.s = SIM_DOC + t.s[t.s.index('"""', 3) + 3:]
    t.rep('BASE, SLOPE, FLOOR = 5.0, 0.5, 1.0', 'BASE, SLOPE, FLOOR, KEEP = 5.0, 0.8, 1.0, 10')
    t.rep("    events, waits = [], {'P': [], 'S': []}\n",
          "    events, waits = [], {'P': [], 'S': []}\n"
          "    recent = [(r['t'], r['cls']) for r in state.get('recent') or []]\n")
    i, j = t.s.index('    def cutoff():'), t.s.index('    def pick(now):')
    t.s = t.s[:i] + CUTOFF + t.s[j:]
    t.rep("                events.append((now, 'start', c['cid'], j + 1, c['cls']))\n",
          "                events.append((now, 'start', c['cid'], j + 1, c['cls']))\n"
          "                recent.append((now, c['cls']))\n                del recent[:-KEEP]\n")
    t.rep("            'ids': {'queue': [c['cid'] for c in queue],",
          "            'recent': [{'t': a, 'cls': c} for a, c in recent],\n"
          "            'ids': {'queue': [c['cid'] for c in queue],")
    t.save(HERE / 'harness' / 'simulator.py')
    T(P06 / 'harness' / 'fit.py').save(HERE / 'harness' / 'fit.py')
    t = T(P06 / 'export.py')
    t.rep('"""Write P06', '"""Write P07')
    t.save(HERE / 'export.py')

    # step replay: the real state carries the recent starts; the report tabulates generic history quantities too
    t = T(P06 / 'token_replay.py')
    t.rep('for P06 (call centre, two customer types, aging rule)', 'for P07 (call centre, two types, cutoff with memory)')
    t.rep("            'w_S': 'longest Standard wait (min)'}\n", FEATURES)
    t.rep("        self.service, self.ptr = list(rec['service']), 0\n",
          "        self.service, self.ptr = list(rec['service']), 0\n"
          "        self.recent = [(r['t'], r['cls']) for r in st['recent']]\n")
    t.rep("                'ids': {'queue': [c for c, _, _ in self.queue], 'servers': ids}}",
          "                'recent': [{'t': a, 'cls': c} for a, c in self.recent],\n"
          "                'ids': {'queue': [c for c, _, _ in self.queue], 'servers': ids}}")
    t.rep("            self.ptr += 1\n",
          "            self.ptr += 1\n            self.recent = (self.recent + [(t, k)])[-KEEP:]\n")
    t.rep("        arr_of = {c: a for c, a, _ in q}\n",
          "        arr_of = {c: a for c, a, _ in q}\n        hist = history_features(real_recent, t)\n")
    t.rep("        # the queue the decision saw:", "        real_recent = list(real.recent)\n        # the queue the decision saw:")
    t.rep("'detail': '', 'n_dec': 0}\n", "'detail': '', 'n_dec': 0, **hist}\n")
    t.rep("                else:\n                    for j in range(N):\n                        a, b = nxt['servers'][j]",
          RECENT_CHECK)
    t.rep("    return int(v) if f.startswith('n_') else int(v / BIN + 1e-9)\n",
          "    if v is None:\n        return -1\n    return int(v) if f in DISCRETE else int(v / BIN + 1e-9)\n")
    t.rep("    return str(b) if f.startswith('n_') else f'{b * BIN",
          "    if b < 0:\n        return 'none in the last 10'\n    return str(b) if f in DISCRETE else f'{b * BIN")
    t.rep("'quantity in the state\\n')", "'quantity in the state (the queue, and the last 10 service starts)\\n')")
    t.save(HERE / 'token_replay.py')

    t = T(P06 / 'run_test.py')
    t.rep("builder's P06 simulator", "builder's P07 simulator")
    t.save(HERE / 'run_test.py')

    t = T(P06 / 'check_errors.py')
    t.s = t.s.replace('method_p06', 'method_p07').replace('P06_test', 'P07_test').replace('of P06', 'of P07')
    i, j = t.s.index('SUITE = {'), t.s.index('def build()')
    t.s = t.s[:i] + SUITE + t.s[j:]
    t.save(HERE / 'check_errors.py')

    t = T(PROJECT / 'problems' / 'P06_aging' / 'make_history.py')
    t.s = t.s.replace('method_p06', 'method_p07').replace("'p06'", "'p07'")
    t.rep('"""History of P06 (two customer types with aging;', '"""History of P07 (two types, cutoff with memory of the last starts;')
    t.rep('Seed 2029 was fixed', 'Seed 2030 was fixed')
    t.rep('seed=2029', 'seed=2030')
    t.rep("st = {'queue': [], 'servers': [None] * 3}", "st = {'queue': [], 'servers': [None] * 3, 'recent': []}")
    t.rep("for s in e['servers']]}",
          "for s in e['servers']],\n                  'recent': [{'t': r['t'] - 30.0, 'cls': r['cls']} for r in e['recent']]}")
    t.save(PROJECT / 'problems' / 'P07_memory' / 'make_history.py')


def test_folder():
    for d in ('reports', 'submissions', 'tmp', 'data'):
        (TEST / d).mkdir(parents=True, exist_ok=True)
    shutil.copytree(PROJECT / 'runs' / 'P01_full' / 'test' / 'engine', TEST / 'engine', dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('__pycache__'))
    for f in ('token_replay.py', 'export.py'):
        shutil.copy(HERE / f, TEST / 'engine' / f)
    shutil.copy(HERE / 'run_test.py', TEST / 'run_test.py')
    shutil.copy(PROJECT / 'problems' / 'P07_memory' / 'data' / 'history.pkl', TEST / 'data' / 'history.pkl')
    (TEST / 'config.json').write_text(json.dumps({'problem': 'P07', 'builder_folder': str(TEST / 'tmp'),
                                                  'deliver_folder': str(TEST / 'tmp'), 'events': True}))


if __name__ == '__main__':
    import runpy
    build()
    runpy.run_path(str(PROJECT / 'problems' / 'P07_memory' / 'make_history.py'), run_name='__main__')
    test_folder()
    print('P07 built')
