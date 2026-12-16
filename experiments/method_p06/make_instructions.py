"""Instructions and documents for the P06 agents, adapted from the P01 ones (same rules, new system).

  python -I experiments/method_p06/make_instructions.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
P01 = HERE.parent / 'method_p01_full'


def read(p):
    return p.read_bytes().decode('utf8').replace('\r\n', '\n')


class T:
    def __init__(self, s):
        self.s = s

    def rep(self, a, b, n=1):
        assert self.s.count(a) == n, (self.s.count(a), a[:90])
        self.s = self.s.replace(a, b)

    def cut(self, a, b, new):
        i, j = self.s.index(a), self.s.index(b)
        self.s = self.s[:i] + new + self.s[j:]


iface = read(HERE / 'builder_interface.md')

# ---- builder
b = T(read(P01 / 'builder_CLAUDE.md'))
b.rep('# Task: build a simulation model of a help desk', '# Task: build a simulation model of a call centre')
b.rep('simulation model of the help desk described below', 'simulation model of the call centre described below')
b.rep('Implement the logic exactly as written (capacity, queue discipline, server rules, thresholds)',
      'Implement the logic exactly as written (queue discipline, rules for which customer is served, thresholds)')
b.rep('(queue lengths, server start rules, balking rules)', '(queue lengths, waits, rules for which customer is served)')
b.rep('of the recorded outputs (`y1`, `y2`, `n_balk`)', 'of the recorded outputs (`y1`, `y2`)')
b.cut('## Data (days 1', '## How you will work', iface)
assert 'n_balk' not in b.s and 'help desk' not in b.s and 'Server 2' not in b.s
(HERE / 'builder_CLAUDE.md').write_text(b.s, encoding='utf8')

# ---- collector
c = T(read(P01 / 'collector_CLAUDE.md'))
c.rep('simulation model of a help desk.', 'simulation model of a call centre.')
c.rep("(for example by tabulating queue lengths at service starts to infer a server's rule)",
      '(for example by tabulating waits or queue lengths at service starts to infer which customer is served)')
i, j = c.s.index('- `data/` (days 1–15):'), c.s.index('- `from_test/round<k>.md`')
c.s = c.s[:i] + """- `data/` (days 1–15):
  - `history.jsonl`: one line per 30-minute period. Fields: `day`, `period` (0–15), `state` (start-of-period state: `queue` = waiting customers in order of arrival, each with arrival time and type `P` or `S`; `servers` = for each of 3 agents `None` or `{arr, cls, elapsed, total}`), `arrivals_premium`, `arrivals_standard` (arrival times in the period), `service` (service requirements of customers who started service, in start order, both types together), and the recorded outputs `y1` (mean wait of the Premium customers who start service in the period) and `y2` (the same for Standard).
  - `events.csv`: the event log, with columns `day, period, time, event, customer, type, agent`. Events are `arrive`, `start`, `depart`; `type` is `P` or `S`; `agent` is 1, 2 or 3 for `start` and `depart`. Customer ids are numbered within each period; customers already in the system at a period start have negative ids.
""" + c.s[j:]
c.rep("""- mismatches per part of the logic: L1 admission (admit or balk), L2 queue discipline (which customer is served), L3 Server 1's start rule, L4 Server 2's start rule, timing (when service ends), and state bookkeeping;
- for admission and each server, a table of decisions by state (number in system, or number waiting): how often the real system and the model admitted, or started a customer;
""", """- mismatches per part of the logic: C1 (whether an agent starts someone), C2 (which type is taken when both types wait), C3 and C4 (which customer within Premium and within Standard), C5 (which agent), timing (when service ends), and state bookkeeping;
- if C2 has mismatches, tables of the type choices by state: by each quantity that describes the queue (numbers waiting and longest wait, by type), and by the pair of these quantities that best predicts the real choices. They show how often the real system and the model took a Standard customer;
- if C3 or C4 has mismatches, the place in its own line of the customer taken, in the real system and in the model;
""")
c.rep('importance shares across Arrivals, Service and Logic', 'importance shares across Premium arrivals, Standard arrivals, Service and Logic')
c.rep('Each input (arrivals, service) is either fixed', 'Each input (Premium arrivals, Standard arrivals, service) is either fixed')
c.rep('1. **Logic:** entities, capacity, queue discipline, every rule for when each server starts and stops work, when each rule is checked, the order of processing at the same instant, how balking works, and the definitions of the outputs `y1`, `y2` and `n_balk`.',
      '1. **Logic:** entities, the queue, every rule for which customer an agent takes and when, which agent serves, when each rule is checked, the order of processing at the same instant, and the definitions of the outputs `y1` and `y2`.')
assert all(x not in c.s for x in ('n_balk', 'help desk', 'L4', 'Server 1', 'balk')), [x for x in ('n_balk', 'help desk', 'L4', 'Server 1', 'balk') if x in c.s]
(HERE / 'collector_CLAUDE.md').write_text(c.s, encoding='utf8')

# ---- reviewer
r = T(read(P01 / 'reviewer_CLAUDE.md'))
r.rep('simulation model of a help desk.', 'simulation model of a call centre.')
r.rep('reproduces the real help desk', 'reproduces the real call centre')
r.rep('- `data/` (the real help desk, days 1–15):', '- `data/` (the real call centre, days 1–15):')
i, j = r.s.index('  - `history.jsonl`:'), r.s.index('- `model_log/round<k>.csv`')
r.s = r.s[:i] + """  - `history.jsonl`: one line per 30-minute period, with `day`, `period`, `state` at the period start, `arrivals_premium`, `arrivals_standard`, `service` (service requirements in start order, both types together), and the outputs `y1` (mean wait of the Premium customers who start service in the period) and `y2` (the same for Standard).
  - `events.csv`: the real event log, with columns `day, period, time, event, customer, type, agent`.
""" + r.s[j:]
r.rep('(who is admitted, which customer is served, when each server starts, how long service takes)',
      '(which customer is served and when, by which agent, how long service takes)')
assert 'help desk' not in r.s and 'n_balk' not in r.s
(HERE / 'reviewer_CLAUDE.md').write_text(r.s, encoding='utf8')

# ---- the decision maker's documents
D = HERE / 'prompts'
D.mkdir(exist_ok=True)
case1 = """A small call centre has three agents (Agent 1, Agent 2 and Agent 3) and one waiting queue. Two types of customers call: **Premium** and **Standard**.

- Premium and Standard customers call at random, independently of each other; the call rates of both types change over the day. The day is split into 16 half-hour periods.
- There is no limit on the number waiting, and nobody hangs up.
- Service is non-preemptive. Service times have the same distribution for both types and for all agents.
- A customer who calls when an agent is free starts service at once, with the lowest-numbered free agent.
- When an agent becomes free and customers are waiting, the agent takes:
  1. the Standard customer who has waited longest, if that customer has waited **at least 5 minutes**;
  2. otherwise the Premium customer who has waited longest;
  3. if no Premium customer is waiting, the Standard customer who has waited longest.
"""
old = 'Service times have the same distribution for both types and for all agents.'
assert case1.count(old) == 1
case2 = case1.replace(old, old[:-1] + ': an **exponential** distribution. Use an exponential distribution when you fit them.')
old3 = '  2. otherwise the Premium customer who has waited longest;'
assert case2.count(old3) == 1
case3 = case2.replace(old3, '  2. otherwise the Premium customer who **called most recently**;')
for k, t in ((1, case1), (2, case2), (3, case3)):
    (D / f'case{k}.md').write_text(t, encoding='utf8')
print('instructions and documents written')
