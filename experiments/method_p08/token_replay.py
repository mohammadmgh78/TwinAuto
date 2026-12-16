"""Step replay of the logic for P08 (call centre, two types, customers hang up). Same method as P01.

For every instant with a real event, the candidate simulator is started in the real state just before it, with
the recorded inputs (arrivals, service requirements, and patience: a customer who hung up in the period hangs
up at its recorded time, the others do not hang up), and run to just before the next real event. What it did is compared with what happened:

  (0) departures at the instant                                  -> timing
      hang-ups at the instant                                    -> C6 hang-up
  (a) decisions: who each agent starts at this instant
        an agent starts someone and the other does not           -> C1 start or idle
        a different type is taken                                 -> C2 type choice
        same type (Premium), another customer                    -> C3 order within Premium
        same type (Standard), another customer                   -> C4 order within Standard
        the right customer on another agent                       -> C5 agent
  (b) events before the next real event                          -> timing
  (c) the state just before the next real event                  -> bookkeeping (ids), timing (remaining service)

Type choices are tabulated against every quantity that describes the queue (numbers waiting and longest wait, by
type) and a generic set of history quantities, the same for any system with these events: the time since the
last event of each kind (arrival, start, completion, hang-up, by type) and, for every ordered pair of kinds, the
number of one since the last of the other (8 + 56). Nothing about the true rule is used: the table of two quantities shown is
the pair that best predicts the REAL choices, by majority within cells, fitted on odd days and checked on even
days and the other way round.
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
BIN = 0.5   # minutes, width of the waiting-time bins
COMPONENTS = ('C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'timing', 'bookkeeping', 'error')
NAMES = {'C1': 'C1 start or idle', 'C2': 'C2 type choice', 'C3': 'C3 order within Premium',
         'C4': 'C4 order within Standard', 'C5': 'C5 which agent', 'C6': 'C6 hang-up', 'timing': 'timing',
         'bookkeeping': 'state bookkeeping', 'error': 'error'}
FEATURES = {'n_P': 'Premium waiting', 'n_S': 'Standard waiting', 'w_P': 'longest Premium wait (min)',
            'w_S': 'longest Standard wait (min)', **td.FEATURES}
CAP = 10    # history quantities: one bin for 10 or more
TYPE = {'P': 'Premium', 'S': 'Standard'}


class RealState:
    def __init__(self, rec):
        st = rec['state']
        self.queue = [(-(i + 1), c['arr'], c['cls']) for i, c in enumerate(st['queue'])]
        self.servers = [None if s is None else (-(100 + j), s['arr'], s['cls'], 0.0, s['elapsed'], s['total'])
                        for j, s in enumerate(st['servers'])]
        self.arr_p, self.arr_s = list(rec['arrivals_premium']), list(rec['arrivals_standard'])
        self.service, self.ptr = list(rec['service']), 0
        self.period = rec['period']
        self.hang = {c: t for t, k, c, _, _ in rec['log'] if k == 'hangup'}
        self.today = td.copy_today(st['today'])
        self.seq = td.sequence(self.today)

    def to_candidate(self, t):
        servers, ids = [], []
        for s in self.servers:
            if s is None:
                servers.append(None)
                ids.append(None)
                continue
            cid, arr, cls, start, e0, total = s
            el = e0 + (t - start)
            if abs(total - el) < EPS:
                el = total
            servers.append({'arr': arr, 'cls': cls, 'elapsed': el, 'total': total})
            ids.append(cid)
        return {'queue': [{'arr': a, 'cls': c, 'patience': (self.hang[i] - a) if i in self.hang else None}
                          for i, a, c in self.queue], 'servers': servers,
                'today': {**td.copy_today(self.today), 'clock': {**self.today['clock'],
                                                               'minutes': self.period * PERIOD_LEN + t}},
                'ids': {'queue': [c for c, _, _ in self.queue], 'servers': ids}}

    def apply(self, t, kind, cid, srv, cls):
        if kind == 'arrive':
            self.queue.append((cid, t, cls))
            td.arrive(self.today, t, cls)
            self.seq.append((t, 'A' + cls))
        elif kind == 'start':
            i = [c for c, _, _ in self.queue].index(cid)
            c, arr, k = self.queue.pop(i)
            self.servers[srv] = (c, arr, k, t, 0.0, self.service[self.ptr])
            self.ptr += 1
            td.start(self.today, t, k, srv + 1, t - arr)
            self.seq.append((t, 'S' + k))
        elif kind == 'hangup':
            i = [c for c, _, _ in self.queue].index(cid)
            c, arr, k = self.queue.pop(i)
            td.hangup(self.today, t, k, t - arr)
            self.seq.append((t, 'H' + k))
        elif kind == 'depart':
            td.complete(self.today, t, cls, srv + 1, self.servers[srv][5])
            self.seq.append((t, 'C' + cls))
            self.servers[srv] = None


def group_steps(log):
    steps = []
    for e in log:
        if steps and abs(e[0] - steps[-1][0]) < 1e-9:
            steps[-1][1].append(e)
        else:
            steps.append((e[0], [e]))
    return steps


def decisions(entries, base):
    start, dep, arr, hang = {}, set(), [], set()
    for _, kind, cid, srv, *_ in entries:
        if kind == 'start':
            start[srv - base] = cid
        elif kind == 'depart':
            dep.add(cid)
        elif kind == 'arrive':
            arr.append(cid)
        elif kind == 'hangup':
            hang.add(cid)
    return start, dep, arr, hang


def replay_record(sim, rec, rng, params=None):
    real, out = RealState(rec), []
    steps = group_steps(rec['log'])
    for k, (t, entries) in enumerate(steps):
        t_next = steps[k + 1][0] if k + 1 < len(steps) else PERIOD_LEN
        st = real.to_candidate(t)
        fixed = {'arrivals_premium': list(real.arr_p), 'arrivals_standard': list(real.arr_s),
                 'service': real.service[real.ptr:], 'patience': {x: list(v) for x, v in rec['patience'].items()}}
        r_start, r_dep, r_arr, r_hang = decisions(entries, 0)
        # the queue the decision saw: everyone waiting before, plus arrivals at this instant
        q = list(real.queue) + [(cid, tt, cls) for tt, kind, cid, _, cls in entries if kind == 'arrive']
        cls_of = {c: cl for c, _, cl in q}
        line = {x: [c for c, _, cl in q if cl == x] for x in 'PS'}
        arr_of = {c: a for c, a, _ in q}
        both = len(r_start) == 1 and line['P'] and line['S']
        # at the decision: arrivals and completions at this instant have happened, the start has not
        hist = td.features(real.seq + [(tt, {'arrive': 'A', 'depart': 'C', 'hangup': 'H'}[kind] + cls)
                                       for tt, kind, _, _, cls in entries if kind != 'start'], t) if both else {}
        for e in entries:
            real.apply(*e)
        nxt = real.to_candidate(t_next)
        n_waiting = len(q)
        res = {'day': rec['day'] + 1, 'period': rec['period'], 'time': round(t, 4), 'n_wait': n_waiting,
               'real_start': r_start, 'model_start': {}, 'blame': [], 'detail': '', 'n_dec': 0, 'n_hang': len(r_hang), **hist}
        for x in 'PS':
            res['n_' + x] = len(line[x])
            res['w_' + x] = (t - arr_of[line[x][0]]) if line[x] else None
        one = len(r_start) == 1
        rc = next(iter(r_start.values())) if one else None
        res['real_type'] = cls_of.get(rc) if one and line['P'] and line['S'] else None
        res['real_place'] = (cls_of[rc], line[cls_of[rc]].index(rc) + 1) if one and rc in cls_of else None
        try:
            o = sim(td.copy_state(st), rec['period'], fixed, rng, params=params, t_start=t,
                    t_stop=max(t + TOL / 2, t_next - TOL), record=True)
            evs = list(o['events'])
            now = [e for e in evs if abs(e[0] - t) < TOL]
            later = [e for e in evs if e[0] >= t + TOL]
            m_start, m_dep, m_arr, m_hang = decisions(now, 1)
            res['model_start'] = m_start
            mc = next(iter(m_start.values())) if len(m_start) == 1 else None
            res['model_type'] = cls_of.get(mc)
            res['model_place'] = (cls_of[mc], line[cls_of[mc]].index(mc) + 1) if mc in cls_of else None
            if m_dep != r_dep:
                res['blame'].append('timing')
                res['detail'] += f'departures at this instant: real {sorted(r_dep)}, model {sorted(m_dep)}; '
                out.append(res)
                continue
            if m_hang != r_hang:
                res['blame'].append('C6')
                res['detail'] += f'hang-ups at this instant: real {sorted(r_hang)}, model {sorted(m_hang)}; '
            if r_start != m_start:
                rs, ms = sorted(r_start.values()), sorted(m_start.values())
                if rs == ms:
                    res['blame'].append('C5')
                elif len(rs) != len(ms):
                    res['blame'].append('C1')
                else:
                    for a, b in zip([c for c in rs if c not in ms], [c for c in ms if c not in rs]):
                        ca, cb = cls_of.get(a), cls_of.get(b)
                        res['blame'].append('C2' if ca != cb else ('C3' if ca == 'P' else 'C4'))

                def show(d):
                    return ', '.join(f'agent {j + 1} starts {TYPE.get(cls_of.get(c), "?")} customer {c}'
                                     for j, c in sorted(d.items())) or 'nobody starts'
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
                            rb = (b['total'] - b['elapsed']) if b.get('total') is not None else None
                            if rb is None or abs((a['total'] - a['elapsed']) - rb) > 1e-4:
                                res['blame'].append('timing')
                                res['detail'] += f'agent {j + 1} remaining service differs; '
                                break
        except Exception:
            res['blame'] = ['error']
            res['detail'] = traceback.format_exc(limit=2).strip().splitlines()[-1][:200]
            res.update(model_start={}, model_type=None, model_place=None)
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
    if f.startswith('t_'):
        return min(int(v / BIN + 1e-9), int(CAP / BIN))
    if f.startswith('c_'):
        return min(int(v), CAP)
    return int(v) if f.startswith('n_') else int(v / BIN + 1e-9)


def _label(f, b):
    if b < 0:
        return 'none today'
    if (f.startswith('t_') and b == int(CAP / BIN)) or (f.startswith('c_') and b == CAP):
        return f'{CAP} or more'
    return str(b) if f.startswith(('n_', 'c_')) else f'{b * BIN:.1f}–{(b + 1) * BIN:.1f}'


def best_pair(dec):
    """The pair of quantities whose cells best predict the real choice across the two halves of the days."""
    best = (-1.0, None)
    B = [{f: _bin(f, s[f]) for f in FEATURES} for s in dec]
    R = [s['real_type'] == 'S' for s in dec]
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
    dec = [s for s in steps if s.get('real_type')]
    one = {f: {} for f in FEATURES}
    place = {}
    for s in steps:
        ok = 'error' not in s['blame'] and 'timing' not in s['blame']
        counts['C1'][0] += bool(s['n_wait'])
        counts['C5'][0] += bool(s['real_start'])
        counts['C6'][0] += s.get('n_hang', 0)
        if s.get('real_type'):
            counts['C2'][0] += 1
        if s.get('real_place'):
            x, p = s['real_place']
            counts['C3' if x == 'P' else 'C4'][0] += 1
            row = place.setdefault(x, {})
            row.setdefault(p, [0, 0])[0] += 1
            if s.get('model_place') and s['model_place'][0] == x:
                row.setdefault(s['model_place'][1], [0, 0])[1] += 1
        for c in ('timing', 'bookkeeping', 'error'):
            counts[c][0] += 1
        for c in set(s['blame']):
            counts[c][1] += 1
            if len(examples[c]) < (6 if c == 'C2' else 3):
                examples[c].append({k: s[k] for k in ('day', 'period', 'time', 'n_P', 'n_S', 'w_P', 'w_S', 'detail')})
        if s.get('real_type') and ok:
            for f in FEATURES:
                r = one[f].setdefault(_bin(f, s[f]), [0, 0, 0, 0])
                r[0] += 1
                r[1] += s['real_type'] == 'S'
                r[2] += s.get('model_type') == 'S'
                r[3] += s.get('model_type') is not None and s['model_type'] != s['real_type']
    acc, pair = best_pair(dec) if dec else (0.0, None)
    two = {}
    if pair:
        for s in dec:
            if 'error' in s['blame'] or 'timing' in s['blame']:
                continue
            c = two.setdefault((_bin(pair[0], s[pair[0]]), _bin(pair[1], s[pair[1]])), [0, 0, 0])
            c[0] += 1
            c[1] += s['real_type'] == 'S'
            c[2] += s.get('model_type') == 'S'
    return {'n_steps': len(steps), 'n_mismatch_steps': sum(1 for s in steps if s['blame']), 'counts': counts,
            'one': {f: {str(k): v for k, v in sorted(d.items())} for f, d in one.items()},
            'pair': pair, 'pair_accuracy': acc, 'two': {f'{a},{b}': v for (a, b), v in sorted(two.items())},
            'place': {x: {str(k): v for k, v in sorted(d.items())} for x, d in place.items()}, 'examples': examples}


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
    md += ('\nC2 is a decision only when both types are waiting. C3 and C4 count the starts of each type. Timing and '
           'bookkeeping are checked only in steps where every decision matched.\n')
    if summ['counts']['C2'][1]:
        md += ('\n**C2 type choice: how often a Standard customer was taken when both types were waiting**, by each '
               'quantity of the queue and by generic quantities of the day so far (time since the last event of each '
               'kind; number of events of one kind since the last of another)\n')
        for f, rows in summ['one'].items():
            md += f'\n| {FEATURES[f]} | Decisions | Real takes Standard | Model takes Standard | Mismatches |\n|---|---|---|---|---|\n'
            for k, (n, r, m, x) in rows.items():
                md += f'| {_label(f, int(k))} | {n} | {r} | {m} | {bold(x)} |\n'
        a, b = summ['pair']
        md += (f"\n**C2 by two quantities.** Of all pairs of these quantities, {FEATURES[a]} and {FEATURES[b]} together "
               f"predict the real choices best ({summ['pair_accuracy']:.1%} on days not used to fit the cells). Each "
               f"cell: real Standard / decisions, and model Standard if different.\n\n")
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
    for x, c in (('P', 'C3'), ('S', 'C4')):
        if summ['counts'][c][1]:
            md += (f'\n**{NAMES[c]}: place in its own line of the {TYPE[x]} customer taken** (1 = waited longest)\n\n'
                   '| Place | Real | Model |\n|---|---|---|\n')
            for k, (r, m) in summ['place'].get(x, {}).items():
                md += f'| {k} | {r} | {m} |\n'
    ex = [(c, e) for c in COMPONENTS for e in summ['examples'][c]]
    if ex:
        md += ('\n**Example mismatches** (time in minutes from the period start; ids as in events.csv; waits in minutes '
               'at that instant)\n\n| Component | Day | Period | Time | Premium waiting (longest wait) | Standard waiting '
               '(longest wait) | What differed |\n|---|---|---|---|---|---|---|\n')
        for c, e in ex:
            w = [f"{e['n_' + x]}" + (f" ({e['w_' + x]:.2f})" if e['w_' + x] is not None else '') for x in 'PS']
            md += f"| {NAMES[c]} | {e['day']} | {e['period']} | {e['time']:.3f} | {w[0]} | {w[1]} | {e['detail'].rstrip('; ')} |\n"
    return md
