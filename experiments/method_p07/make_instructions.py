"""Instructions, documents and runner for P07, adapted from the P06 ones (state gains `recent`; new prompt, tags, caps).

  python -I experiments/method_p07/make_instructions.py
"""
raise SystemExit('superseded: the P07 files are now edited directly')

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
P06 = HERE.parent / 'method_p06'


def read(p):
    return p.read_bytes().decode('utf8').replace('\r\n', '\n')


class T:
    def __init__(self, p):
        self.s = read(p)

    def rep(self, a, b, n=1):
        assert self.s.count(a) == n, (self.s.count(a), a[:120])
        self.s = self.s.replace(a, b)

    def save(self, p):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.s, encoding='utf8')


RECENT = ('`recent` (the last 10 service starts before that time, oldest first, each with its time `t` in minutes from '
          'the period start, negative if it was before the period start, and its type; fewer than 10 at the start of a day)')

# ---- builder (interface section is inside builder_CLAUDE.md)
b = T(P06 / 'builder_CLAUDE.md')
b.rep("`{'queue': [c, ...], 'servers': [s1, s2, s3], 'ids': ids}`",
      "`{'queue': [c, ...], 'servers': [s1, s2, s3], 'recent': [r, ...], 'ids': ids}`")
b.rep("  - `ids` (optional):", "  - `recent`: the last 10 service starts before `t_start` (fewer at the start of a day), oldest first, each "
      "`{'t': time, 'cls': 'P' or 'S'}`; times are relative to the **period start**. Every service start counts, "
      "also of a customer who did not wait. Keep it up to date as customers start service\n  - `ids` (optional):")
b.rep("in the same format as the input `state` including `'ids'`,",
      "in the same format as the input `state` including `'ids'` and `'recent'`,")
b.save(HERE / 'builder_CLAUDE.md')

# ---- collector
c = T(P06 / 'collector_CLAUDE.md')
c.rep("`servers` = for each of 3 agents `None` or `{arr, cls, elapsed, total}`)",
      "`servers` = for each of 3 agents `None` or `{arr, cls, elapsed, total}`; " + RECENT + ")")
c.rep("by each quantity that describes the queue (numbers waiting and longest wait, by type), and by the pair",
      "by each quantity that describes the queue (numbers waiting and longest wait, by type) and by each quantity of the "
      "last 10 service starts (starts and time since the last start of each type, type of the last start, number of "
      "Premium among the last 3 and 5 starts), and by the pair")
c.save(HERE / 'collector_CLAUDE.md')

# ---- reviewer (the state description; interface.md comes from the builder's instructions)
r = T(P06 / 'reviewer_CLAUDE.md')
r.rep("`state` at the period start,", "`state` at the period start (with the queue, the agents and " + RECENT + "),")
r.save(HERE / 'reviewer_CLAUDE.md')

# ---- the decision maker's document: one error (a fixed cutoff), the same text as P06 case 1
(HERE / 'prompts').mkdir(exist_ok=True)
(HERE / 'prompts' / 'case1.md').write_text(read(P06 / 'prompts' / 'case1.md'), encoding='utf8')

# ---- runner
x = T(P06 / 'p06_experiment.py')
i = x.s.index('"""', 3) + 3
x.s = '''"""P07 (P06 system, but the cutoff depends on the recent service starts): our test against an LLM reviewer.

Case 1: the documents give a fixed cutoff of 5 minutes (true: max(1, 5 - 0.8 x Premium starts since the last
Standard start)). One error, in the logic. Haiku 5.5 for every agent, with thinking summaries recorded
(--thinking-display summarized). Generated from method_p06/p06_experiment.py by make_instructions.py.

  python -I experiments/method_p07/p07_experiment.py setup --level 1 --reps 1
  python -I experiments/method_p07/p07_experiment.py batch --level 1 --reps 1
  python -I experiments/method_p07/p07_experiment.py post --level 1 --arm review --rep 1
  python -I experiments/method_p07/p07_experiment.py usage
"""''' + x.s[i:]
for a, z in [("'P06_test'", "'P07_test'"), ("SET = 'p06'", "SET = 'p07'"), ("PREFIX = 'P06'", "PREFIX = 'P07'"),
             ("'agent_runs_p06'", "'agent_runs_p07'"), ('COST_CAP = 10.0', 'COST_CAP = 3.0'),
             ("default=[1, 2, 3]", "default=[1]")]:
    x.rep(a, z)
x.rep("cmd += ia.FLAGS + ['--model', MODEL]", "cmd += ia.FLAGS + ['--model', MODEL] + THINKING")
x.rep("MAX_ROUNDS = 8\n", "THINKING = ['--thinking-display', 'summarized']\nMAX_ROUNDS = 8\n")
x.s = x.s.replace('C6{level}_{arm}', 'C7{level}_{arm}').replace('C6{base["level"]}', 'C7{base["level"]}')
assert 'P06' not in x.s.replace('P06 system', '') and 'C6{' not in x.s, [m for m in re.findall('.*P06.*', x.s)]
x.save(HERE / 'p07_experiment.py')
print('written')
