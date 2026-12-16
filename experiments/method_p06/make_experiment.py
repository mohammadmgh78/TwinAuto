"""Generate p06_experiment.py and p06_analysis.py from the P01 scripts (same design, new system)."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P01 = HERE.parent / 'method_p01_full'


def read(p):
    return p.read_bytes().decode('utf8').replace('\r\n', '\n')


s = read(P01 / 'stack_experiment.py')


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100])
    s = s.replace(a, b)


# header
i = s.index('"""', 3) + 3
s = '''"""P06 (call centre, two customer types, aging rule): our test against an LLM reviewer. Haiku 5.5 for every agent.

Cases (errors in the decision maker's documents, prompts/case<n>.md; each case adds one):
  1  fixed cutoff of 5 minutes (true: max(1, 5 - 0.5 x number of Standard customers waiting))
  2  + exponential service times (true: lognormal)
  3  + the most recent Premium customer goes first (true: the one who waited longest)
The collector keeps a distribution family that the documents name until a report contradicts it.
Same design as method_p01_full/stack_experiment.py (arms replay and review), generated from it by make_experiment.py.

  python -I experiments/method_p06/p06_experiment.py setup --level 1 --reps 1 2 3
  python -I experiments/method_p06/p06_experiment.py batch --level 1 --reps 1 2 3
  python -I experiments/method_p06/p06_experiment.py post --level 1 --arm review --rep 1
  python -I experiments/method_p06/p06_experiment.py usage
"""''' + s[i:]
rep("TEST = RUNS / 'P01F_test'\n", "TEST = RUNS / 'P06_test'\n")
i, j = s.index("SET = sys.argv"), s.index("LEDGER = OUT")
s = s[:i] + "SET = 'p06'\nPREFIX = 'P06'\nOUT = PROJECT / 'results' / 'agent_runs_p06'\n" + s[j:]
rep("CE = _load('collector_experiment', HERE / 'collector_experiment.py')",
    "P01DIR = HERE.parent / 'method_p01_full'\nCE = _load('collector_experiment', P01DIR / 'collector_experiment.py')")
rep("AE, MW, ia = CE.AE, CE.MW, CE.ia\n", """AE, ia = CE.AE, CE.ia
AE.TEST = TEST
NOTE = CE.NOTE.replace('how the help desk works', 'how the call centre works').replace(
    'If the data or a validation report clearly contradict what I wrote, follow the evidence.',
    'If a validation report clearly contradicts what I wrote, follow the evidence.')
assert 'help desk' not in NOTE and 'If a validation report clearly' in NOTE
""")
rep("    if SET == 'p01n':\n        for old, new in", "    if True:\n        for old, new in")
# setup
i, j = s.index("def setup("), s.index("# ---------------------------------------------------------------- agents")
s = s[:i] + '''def setup(level, reps, arms=ARMS):
    sys.path.insert(0, str(HERE))
    from export import export_data
    with open(TEST / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    prompt = (HERE / 'prompts' / f'case{level}.md').read_text(encoding='utf8')
    for arm in arms:
        for rep in reps:
            r = root(level, arm, rep)
            if r.exists():
                raise SystemExit(f'{r} exists')
            bd, co = r / 'builder', r / 'collector'
            for d in ('sim', 'tmp'):
                (bd / d).mkdir(parents=True)
            for d in ('documents', 'spec', 'from_test', 'tmp'):
                (co / d).mkdir(parents=True)
            export_data(data['repair'], bd / 'data', events=True)
            export_data(data['repair'], co / 'data', events=True)
            (co / 'documents' / 'user_prompt.md').write_text(prompt, encoding='utf8')
            (co / 'documents' / 'decision_maker_note.md').write_text(NOTE, encoding='utf8')
            (co / 'log.md').write_text('# Collector log\\n', encoding='utf8')
            (co / 'conversation.md').write_text('# Conversation with the decision maker\\n', encoding='utf8')
            (bd / 'CLAUDE.md').write_text((HERE / 'builder_CLAUDE.md').read_text(encoding='utf8')
                                          .replace('{folder}', str(bd)), encoding='utf8')
            text = (HERE / 'collector_CLAUDE.md').read_text(encoding='utf8')
            text = text.replace('{folder}', str(co)).replace('{builder_claude}', str(bd / 'CLAUDE.md'))
            (co / 'CLAUDE.md').write_text(collector_text(text, arm), encoding='utf8')
            if arm == 'review':
                v = r / 'reviewer'
                for d in ('description', 'submission', 'model_log', 'reports', 'tmp'):
                    (v / d).mkdir(parents=True)
                shutil.copytree(co / 'documents', v / 'documents')
                export_data(data['repair'], v / 'data', events=True)
                (v / 'interface.md').write_text(interface_text(), encoding='utf8')
                (v / 'CLAUDE.md').write_text((HERE / 'reviewer_CLAUDE.md').read_text(encoding='utf8')
                                             .replace('{folder}', str(v)), encoding='utf8')
            print('ready', r)


''' + s[j:]
# the simulator's own event log
rep("w.writerow(['day','period','time','event','customer','server'])", "w.writerow(['day','period','time','event','customer','type','agent'])")
rep("{'arrivals':r['arrivals'],'service':r['service']}",
    "{'arrivals_premium':r['arrivals_premium'],'arrivals_standard':r['arrivals_standard'],'service':r['service']}")
rep("    for t,e,c,sv in o['events']: w.writerow([r['day'],r['period'],round(float(t),6),e,c,'' if sv is None else sv])",
    "    for t,e,c,sv,cls in o['events']: w.writerow([r['day'],r['period'],round(float(t),6),e,c,cls,'' if sv is None else sv])")
# scoring tags: P01F_N... -> P01F_C6...
s = s.replace("{PREFIX[-1]}{level}_{arm}", "C6{level}_{arm}")
s = s.replace('{PREFIX[-1]}{base["level"]}', 'C6{base["level"]}')
assert 'PREFIX[-1]' not in s
# held-out: own CRPS with three inputs
rep("        c = AE.ensemble_crps(snap, data['certify'])\n        cref = AE.ensemble_crps(PROJECT / 'extension' / 'p01_runs' / 'correct', data['certify'])\n",
    "        c = ensemble_crps(snap, data['certify'])\n        cref = ensemble_crps(HERE / 'harness_runs' / 'correct', data['certify'])\n")
rep("def post(level, arm, rep):\n", '''def ensemble_crps(folder, records, R=100, seed=5):
    import types
    import numpy as np
    sys.path.insert(0, str(TEST))
    from engine import runner
    cwd = os.getcwd()
    os.chdir(folder)
    sys.path.insert(0, str(Path(folder) / 'sim'))
    try:
        mod = _load(f'm{abs(hash(str(folder)))}', Path(folder) / 'sim' / 'simulator.py')
        cand = types.SimpleNamespace(simulate_period=lambda st, p, fx, m, rng: {
            'y': tuple(float('nan') if v is None else float(v) for v in mod.simulate_period(st, p, fx, rng)['y'])})
        reps = runner.run_config(cand, records, (0, 0, 0), R, None, np.random.default_rng(seed),
                                 ('arrivals_premium', 'arrivals_standard', 'service'))['reps']
    finally:
        os.chdir(cwd)
        sys.path.pop(0)
    y = np.array([r['y'] for r in records], dtype=float)
    return [AE.crps(reps[:, :, k], y[:, k]) for k in range(2)]


def post(level, arm, rep):
''')
rep("    ap.add_argument('--set', choices=['p01n', 'p01s'], default='p01n')\n", "")
rep("str(level), '--arm', arm, '--rep', str(rep), '--set', SET], cwd=PROJECT,", "str(level), '--arm', arm, '--rep', str(rep)], cwd=PROJECT,")
for bad in ('MW.', "'p01n'", 'P01N', 'P01F_test'):
    assert bad not in s, bad
(HERE / 'p06_experiment.py').write_text(s, encoding='utf8')

a = read(P01 / 'stack_analysis.py')
a = a.replace("SET = sys.argv[1] if len(sys.argv) > 1 else 'p01n'", "SET = 'p06'")
i, j = a.index("PLANTED = {"), a.index("TOK = [")
a = a[:i] + "PLANTED = {1: {'C2'}, 2: {'C2', 'service'}, 3: {'C2', 'service', 'C3'}}\n" + a[j:]
a = re.sub(r'^"""Compare.*?"""', '"""Compare the two arms of the P06 experiment (from method_p01_full/stack_analysis.py)."""', a, flags=re.S)
(HERE / 'p06_analysis.py').write_text(a, encoding='utf8')
print('generated')
