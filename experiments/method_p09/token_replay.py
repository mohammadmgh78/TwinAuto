"""Step replay of the logic for P09 (help desk, three agents, one queue). Same method as P01 and P08.

For every instant with a real event, the candidate simulator is started in the real state just before it, with
the recorded inputs (arrival times; service requirements of each agent's calls, in order), and run to just before the
next real event. What it did is compared with what happened:

  (0) departures at the instant                                  -> timing
  (a) decisions: who each agent starts at this instant
        someone starts in one and not in the other, or a
        different number start                                   -> C1 start or wait
        another customer is taken                                -> C2 which customer
        the right customer on another agent                      -> C3 which agent
  (b) events before the next real event                          -> timing
  (c) the state just before the next real event                  -> bookkeeping (ids), timing (remaining service)

Start-or-wait decisions (someone is waiting and an agent is free) are tabulated against every quantity that
describes the queue and the agents (number waiting, longest wait, which agents are free) and a generic set of history
quantities, the same for any system with these events: the time since the last event of each kind (arrival, start by
agent 1, 2, 3, completion by agent 1, 2, 3) and, for every ordered pair of kinds, the number of one since the last of
the other (7 + 42). Nothing about the true rule is used: the table of two quantities shown is the pair that best
predicts the REAL decisions, by majority within cells, fitted on odd days and checked on even days and the other way
round.
"""
import itertools
import traceback

import numpy as np

try:
    from . import today as td
except ImportError:
    import today as td

PERIOD_LEN = 30.0
TOL = 1e-6
EPS = 1e-9
N = 3
BIN = 0.5   # minutes, width of the time bins
COMPONENTS = ('C1', 'C2', 'C3', 'timing', 'bookkeeping', 'error')
NAMES = {'C1': 'C1 start or wait', 'C2': 'C2 which customer', 'C3': 'C3 which agent', 'timing': 'timing',
         'bookkeeping': 'state bookkeeping', 'error': 'error'}
FEATURES = {'n': 'callers waiting', 'w': 'longest wait (min)', 'free': 'free agents', **td.FEATURES}
CAP = 10    # history quantities: one bin for 10 or more


class RealState:
    def __init__(self, rec):
        st = rec['state']
        self.queue = [(-(i + 1), c['arr']) for i, c in enumerate(st['queue'])]
        self.servers = [None if s is None else (-(100 + j), s['arr'], 0.0, s['elapsed'], s['total'])
                        for j, s in enumerate(st['servers'])]
        self.arrivals = list(rec['arrivals'])
        self.service = {j: list(v) for j, v in rec['service'].items()}
        self.ptr = {j: 0 for j in self.service}
        self.period = rec['period']
        self.today = td.copy_today(st['today'])
        self.seq = td.sequence(self.today)

    def to_candidate(self, t):
        servers, ids = [], []
        for s in self.servers:
            if s is None:
                servers.append(None)
                ids.append(None)
                continue
            cid, arr, start, e0, total = s
            el = e0 + (t - start)
            if abs(total - el) < EPS:
                el = total
            servers.append({'arr': arr, 'elapsed': el, 'total': total})
            ids.append(cid)
        return {'queue': [{'arr': a} for _, a in self.queue], 'servers': servers,
                'today': {**td.copy_today(self.today), 'clock': {**self.today['clock'],
                                                               'minutes': self.period * PERIOD_LEN + t}},
                'ids': {'queue': [c for c, _ in self.queue], 'servers': ids}}

    def fixed(self):
        return {'arrivals': list(self.arrivals), 'service': {j: v[self.ptr[j]:] for j, v in self.service.items()}}

    def apply(self, t, kind, cid, agent):
        if kind == 'arrive':
            self.queue.append((cid, t))
            td.arrive(self.today, t)
            self.seq.append((t, 'A'))
        elif kind == 'start':
            i = [c for c, _ in self.queue].index(cid)
            c, arr = self.queue.pop(i)
            j = str(agent)
            self.servers[agent - 1] = (c, arr, t, 0.0, self.service[j][self.ptr[j]])
            self.ptr[j] += 1
            td.start(self.today, t, agent, t - arr)
            self.seq.append((t, f'S{agent}'))
        else:
            s = self.servers[agent - 1]
            td.complete(self.today, t, agent, s[4])
            self.seq.append((t, f'C{agent}'))
            self.servers[agent - 1] = None


def group_steps(log):
    steps = []
    for e in log:
        if steps and abs(e[0] - steps[-1][0]) < 1e-9:
            steps[-1][1].append(e)
        else:
            steps.append((e[0], [e]))
    return steps


def decisions(entries):
    start, dep = {}, set()
    for _, kind, cid, agent in entries:
        if kind == 'start':
            start[agent] = cid
        elif kind == 'depart':
            dep.add(cid)
    return start, dep


def free_label(mask):
    return ', '.join(str(j) for j in (1, 2, 3) if mask & (1 << (j - 1))) or 'none'


def replay_record(sim, rec, rng, params=None):
    real, out = RealState(rec), []
    steps = group_steps(rec['log'])
    for k, (t, entries) in enumerate(steps):
        t_next = steps[k + 1][0] if k + 1 < len(steps) else PERIOD_LEN
        st = real.to_candidate(t)
        fixed = real.fixed()
        r_start, r_dep = decisions(entries)
        # the decision sees: everyone waiting before, arrivals at this instant; agents free after the completions
        q = list(real.queue) + [(cid, tt) for tt, kind, cid, _ in entries if kind == 'arrive']
        ids_q = [c for c, _ in q]
        gone = {a for _, kind, _, a in entries if kind == 'depart'}
        mask = sum(1 << j for j in range(N) if real.servers[j] is None or (j + 1) in gone)
        decide = bool(q) and bool(mask)
        hist = td.features(real.seq + [(tt, 'A' if kind == 'arrive' else f'C{a}')
                                       for tt, kind, _, a in entries if kind != 'start'], t) if decide else {}
        for e in entries:
            real.apply(*e)
        nxt = real.to_candidate(t_next)
        res = {'day': rec['day'] + 1, 'period': rec['period'], 'time': round(t, 4), 'n': len(q),
               'w': (t - q[0][1]) if q else None, 'free': mask, 'decide': decide,
               'real_start': r_start, 'model_start': {}, 'blame': [], 'detail': '', **hist}
        res['real_go'] = bool(r_start) if decide else None
        res['real_place'] = [ids_q.index(c) + 1 for c in r_start.values() if c in ids_q]
        try:
            o = sim(td.copy_state(st), rec['period'], fixed, rng, params=params, t_start=t,
                    t_stop=max(t + TOL / 2, t_next - TOL), record=True)
            evs = [tuple(e[:4]) for e in o['events']]
            now = [e for e in evs if abs(e[0] - t) < TOL]
            later = [e for e in evs if e[0] >= t + TOL]
            m_start, m_dep = decisions(now)
            res['model_start'] = m_start
            res['model_go'] = bool(m_start) if decide else None
            res['model_place'] = [ids_q.index(c) + 1 for c in m_start.values() if c in ids_q]
            if m_dep != r_dep:
                res['blame'].append('timing')
                res['detail'] += f'departures at this instant: real {sorted(r_dep)}, model {sorted(m_dep)}; '
                out.append(res)
                continue
            if r_start != m_start:
                rs, ms = sorted(r_start.values()), sorted(m_start.values())
                if rs == ms:
                    res['blame'].append('C3')
                elif len(rs) != len(ms):
                    res['blame'].append('C1')
                else:
                    res['blame'].append('C2')

                def show(d):
                    return ', '.join(f'agent {j} starts customer {c}' for j, c in sorted(d.items())) or 'nobody starts'
                res['detail'] += f'real: {show(r_start)}; model: {show(m_start)}; '
            if not res['blame'] and later:
                res['blame'].append('timing')
                res['detail'] += 'model events before the next real event: ' + \
                    ', '.join(f'{e[0]:.3f} {e[1]} customer {e[2]}' for e in later[:3]) + '; '
            if not res['blame']:
                ms = o['state']
                ids = ms.get('ids', {})
                if list(ids.get('queue', [])) != nxt['ids']['queue'] or \
                        list(ids.get('servers', [])) != nxt['ids']['servers']:
                    res['blame'].append('bookkeeping')
                    res['detail'] += (f"state at {t_next:.3f}: real queue {nxt['ids']['queue']} agents "
                                      f"{nxt['ids']['servers']}, model queue {ids.get('queue')} agents {ids.get('servers')}; ")
                else:
                    for j in range(N):
                        a, b = nxt['servers'][j], ms['servers'][j]
                        if a is not None:
                            rb = (b['total'] - b['elapsed']) if b and b.get('total') is not None else None
                            if rb is None or abs((a['total'] - a['elapsed']) - rb) > 1e-4:
                                res['blame'].append('timing')
                                res['detail'] += f'agent {j + 1} remaining service differs; '
                                break
        except Exception:
            res['blame'] = ['error']
            res['detail'] = traceback.format_exc(limit=2).strip().splitlines()[-1][:200]
            res.update(model_start={}, model_go=None, model_place=[])
        out.append(res)
    return out


def replay(sim, records, seed=2026, params=None):
    rng = np.random.default_rng(seed)
    steps = []
    for rec in records:
        steps.extend(replay_record(sim, rec, rng, params))
    return summarize(steps), steps


# ---------------------------------------------------------------- summary

def _bin(f, v):
    if v is None:
        return -1
    if f == 'free':
        return int(v)
    if f.startswith('t_'):
        return min(int(v / BIN + 1e-9), int(CAP / BIN))
    if f.startswith('c_'):
        return min(int(v), CAP)
    return int(v) if f == 'n' else int(v / BIN + 1e-9)


def _label(f, b):
    if f == 'free':
        return free_label(b)
    if b < 0:
        return 'none today'
    if (f.startswith('t_') and b == int(CAP / BIN)) or (f.startswith('c_') and b == CAP):
        return f'{CAP} or more'
    return str(b) if f in ('n',) or f.startswith('c_') else f'{b * BIN:.1f}–{(b + 1) * BIN:.1f}'


def best_pair(dec):
    """The pair of quantities whose cells best predict the real decision across the two halves of the days."""
    best = (-1.0, None)
    B = [{f: _bin(f, s[f]) for f in FEATURES} for s in dec]
    R = [s['real_go'] for s in dec]
    H = [s['day'] % 2 for s in dec]
    for pair in itertools.combinations(FEATURES, 2):
        key = [(b[pair[0]], b[pair[1]]) for b in B]
        hit = n = 0
        for half in (0, 1):
            cells, tot = {}, [0, 0]
            for k, r, h in zip(key, R, H):
                if h == half:
                    cells.setdefault(k, [0, 0])[r] += 1
                    tot[r] += 1
            for k, r, h in zip(key, R, H):
                if h != half:
                    c = cells.get(k, tot)
                    hit += (c[1] > c[0]) == r
                    n += 1
        if n and hit / n > best[0]:
            best = (hit / n, pair)
    return best


def summarize(steps):
    counts = {c: [0, 0] for c in COMPONENTS}
    examples = {c: [] for c in COMPONENTS}
    dec = [s for s in steps if s['decide']]
    one = {f: {} for f in FEATURES}
    place = {}
    for s in steps:
        ok = 'error' not in s['blame'] and 'timing' not in s['blame']
        counts['C1'][0] += s['decide']
        counts['C2'][0] += len(s['real_start'])
        counts['C3'][0] += len(s['real_start'])
        for p in s['real_place']:
            place.setdefault(p, [0, 0])[0] += 1
        for p in s.get('model_place') or []:
            place.setdefault(p, [0, 0])[1] += 1
        for c in ('timing', 'bookkeeping', 'error'):
            counts[c][0] += 1
        for c in set(s['blame']):
            counts[c][1] += 1
            if len(examples[c]) < (6 if c == 'C1' else 3):
                examples[c].append({k: s[k] for k in ('day', 'period', 'time', 'n', 'w', 'free', 'detail')})
        if s['decide'] and ok:
            for f in FEATURES:
                r = one[f].setdefault(_bin(f, s[f]), [0, 0, 0, 0])
                r[0] += 1
                r[1] += s['real_go']
                r[2] += bool(s.get('model_go'))
                r[3] += 'C1' in s['blame']
    acc, pair = best_pair(dec) if dec else (0.0, None)
    two = {}
    if pair:
        for s in dec:
            if 'error' in s['blame'] or 'timing' in s['blame']:
                continue
            c = two.setdefault((_bin(pair[0], s[pair[0]]), _bin(pair[1], s[pair[1]])), [0, 0, 0])
            c[0] += 1
            c[1] += s['real_go']
            c[2] += bool(s.get('model_go'))
    return {'n_steps': len(steps), 'n_mismatch_steps': sum(1 for s in steps if s['blame']), 'counts': counts,
            'one': {f: {str(k): v for k, v in sorted(d.items())} for f, d in one.items()},
            'pair': pair, 'pair_accuracy': acc, 'two': {f'{a},{b}': v for (a, b), v in sorted(two.items())},
            'place': {str(k): v for k, v in sorted(place.items())}, 'examples': examples}


def to_markdown(summ):
    def bold(m):
        return f'**{m}**' if m else '0'

    md = '### Part 1. Logic: step replay\n\n'
    md += (f"Every instant with a real event was replayed: the simulator was started in the recorded state just before "
           f"it, with the recorded inputs, and run to the next recorded event. Steps: {summ['n_steps']}; steps with a "
           f"mismatch: {summ['n_mismatch_steps']}.\n\n| Component | Decisions checked | Mismatches |\n|---|---|---|\n")
    for c in COMPONENTS:
        n, m = summ['counts'][c]
        if c == 'error' and not m:
            continue
        md += f"| {NAMES[c]} | {n}{' (steps checked)' if c in ('timing', 'bookkeeping', 'error') else ''} | {bold(m)} |\n"
    md += ('\nC1 is a decision whenever someone is waiting (callers who arrive at that instant included) and an agent '
           'is free (agents who finish a call at that instant included). C2 and C3 count the starts. Timing and '
           'bookkeeping are checked only in steps where every decision matched.\n')
    if summ['counts']['C1'][1]:
        md += ('\n**C1 start or wait: how often someone started when someone was waiting and an agent was free**, by '
               'each quantity of the queue and the agents and by generic quantities of the day so far (time since the '
               'last event of each kind; number of events of one kind since the last of another)\n')
        for f, rows in summ['one'].items():
            md += f'\n| {FEATURES[f]} | Decisions | Real starts someone | Model starts someone | Mismatches |\n|---|---|---|---|---|\n'
            for k, (n, r, m, x) in rows.items():
                md += f'| {_label(f, int(k))} | {n} | {r} | {m} | {bold(x)} |\n'
        a, b = summ['pair']
        md += (f"\n**C1 by two quantities.** Of all pairs of these quantities, {FEATURES[a]} and {FEATURES[b]} together "
               f"predict the real decisions best ({summ['pair_accuracy']:.1%} on days not used to fit the cells). Each "
               f"cell: real starts / decisions, and model starts if different.\n\n")
        cells = {tuple(map(int, k.split(','))): v for k, v in summ['two'].items()}
        A, B = sorted({k[0] for k in cells}), sorted({k[1] for k in cells})
        if len(B) > len(A):     # the longer quantity in rows
            A, B, cells, a, b = B, A, {(y, x): v for (x, y), v in cells.items()}, b, a
        md += f'| {FEATURES[a]} \\ {FEATURES[b]} | ' + ' | '.join(_label(b, x) for x in B) + ' |\n|' + '---|' * (len(B) + 1) + '\n'
        for x in A:
            row = []
            for y in B:
                v = cells.get((x, y))
                row.append('' if v is None else f'{v[1]}/{v[0]}' + (f' (model **{v[2]}**)' if v[2] != v[1] else ''))
            md += f'| {_label(a, x)} | ' + ' | '.join(row) + ' |\n'
    if summ['counts']['C2'][1]:
        md += ('\n**C2 which customer: place in the queue of the customer taken** (1 = waited longest)\n\n'
               '| Place | Real | Model |\n|---|---|---|\n')
        for k, (r, m) in summ['place'].items():
            md += f'| {k} | {r} | {m} |\n'
    ex = [(c, e) for c in COMPONENTS for e in summ['examples'][c]]
    if ex:
        md += ('\n**Example mismatches** (time in minutes from the period start; ids as in events.csv)\n\n'
               '| Component | Day | Period | Time | Waiting (longest wait) | Free agents | What differed |\n'
               '|---|---|---|---|---|---|---|\n')
        for c, e in ex:
            w = f"{e['n']}" + (f" ({e['w']:.2f})" if e['w'] is not None else '')
            md += (f"| {NAMES[c]} | {e['day']} | {e['period']} | {e['time']:.3f} | {w} | {free_label(e['free'])} | "
                   f"{e['detail'].rstrip('; ')} |\n")
    return md
