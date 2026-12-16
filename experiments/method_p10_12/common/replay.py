"""Step replay of the logic (P1-P5) for systems with several servers and stations.

For every instant with a real event, the candidate simulator is started in the real state just before it, with the
recorded inputs (arrivals with their attributes; the service requirements of each server's jobs, in order; with
abandonment, the patience of the jobs that abandon), and run to just before the next real event. What it did is
compared with what happened:

  (0) completions at the instant                                   -> timing
      abandonments at the instant (systems with abandonment)       -> abandonment
  (a) decisions: for each server, whether it starts a job and which
        it starts in one and not in the other                      -> C1 start or wait
        another job is taken                                       -> C2 which job
        the right job on another server                            -> C3 which server
  (b) events before the next real event                            -> timing (abandonment if the event is one)
  (c) the state just before the next real event                    -> bookkeeping (ids), timing (remaining service)

A start-or-wait decision is a server that is free at the instant (after the completions at it) while a job it can
serve waits at its station (jobs arriving at the instant included) and is not taken by another server at that
instant. Decisions are tabulated against quantities of the deciding server and its station (which server; jobs it can
serve waiting; their longest wait; jobs waiting at every station; free servers; the server's time since its last
completion, completions today, and the length of the work spell that ended with its last completion) and a generic set
of history quantities, the same for any system with these events: the time since the last event of each kind (arrival,
start by each server, completion by each server, abandonment) and, for every ordered pair of kinds, the number of one
since the last of the other.

A class-choice decision (systems whose jobs have a class) is a start by a server while jobs of two or more classes that
it can serve wait, not taken by another server at that instant. Its outcome is the class of the job taken. Decisions
are tabulated against the number and the longest wait of the waiting jobs of each class and the generic history
quantities with arrivals and abandonments counted by class.

Nothing about the true rule is used: the table of two quantities shown is the pair that best predicts the REAL
decisions, by majority within cells, fitted on odd days and checked on even days and the other way round.
"""
import itertools
import traceback

import numpy as np

from engine import today as td

PERIOD_LEN = 30.0
TOL = 1e-6
COMPONENTS = ('C1', 'C2', 'C3', 'timing', 'bookkeeping', 'error')
COMPONENTS_AB = ('C1', 'C2', 'C3', 'abandonment', 'timing', 'bookkeeping', 'error')
WAIT_EDGES = (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 25, 30, 35, 40, 50, 60)   # class-wait bins (minutes)


class Replay:
    def __init__(self, P):
        self.P = P
        N = P.N
        self.AB = bool(getattr(P, 'ABANDON', False))
        self.COMP = COMPONENTS_AB if self.AB else COMPONENTS
        ab1 = getattr(P, 'ABANDON_NAME', 'abandonment')
        ab2 = getattr(P, 'ABANDON_PLURAL', 'abandonments')
        self.KINDS = ['A'] + [f'S{j}' for j in range(1, N + 1)] + [f'C{j}' for j in range(1, N + 1)] + \
            (['H'] if self.AB else [])
        nm = {'A': 'arrival', **{f'S{j}': f'start by {P.SERVER_NAMES[j]}' for j in range(1, N + 1)},
              **{f'C{j}': f'completion by {P.SERVER_NAMES[j]}' for j in range(1, N + 1)}, 'H': ab1}
        nm2 = {'A': 'arrivals', **{f'S{j}': f'starts by {P.SERVER_NAMES[j]}' for j in range(1, N + 1)},
               **{f'C{j}': f'completions by {P.SERVER_NAMES[j]}' for j in range(1, N + 1)}, 'H': ab2}
        loc = {'server': ('deciding server', 'cat'),
               'n': (f'{P.JOBS} it can serve waiting', (1, 10)),
               'w': ('their longest wait (min)', (1, 20)),
               **{f'q_{k}': (f'{P.JOBS} waiting in {k}', (1, 10)) for k in P.STATIONS},
               'free': ('free servers', (1, 10)),
               'own_t': ('its time since its last completion (min)', (1, 20)),
               'own_n': ('its completions today', (5, 50)),
               'own_spell': ('length of its work spell that ended with its last completion (min)', (10, 150))}
        self.LOCAL = list(loc)
        gen = {**{f't_{k}': (f'time since the last {nm[k]} (min)', (1, 20)) for k in self.KINDS},
               **{f'c_{a}_{b}': (f'{nm2[a]} since the last {nm[b]}', (1, 10))
                  for a in self.KINDS for b in self.KINDS if a != b}}
        self.F = {**loc, **gen}
        # class choice (C2), only for systems whose jobs have a class
        self.CLASSES = list(P.ATTR_VALUES) if getattr(P, 'ATTR_VALUES', None) else []
        if self.CLASSES:
            cn = getattr(P, 'CLASS_NAMES', {v: str(v) for v in self.CLASSES})
            self.CN = cn
            self.KINDS2 = [f'A_{v}' for v in self.CLASSES] + [f'S{j}' for j in range(1, N + 1)] + \
                [f'C{j}' for j in range(1, N + 1)] + ([f'H_{v}' for v in self.CLASSES] if self.AB else [])
            n1 = {**{f'A_{v}': f'arrival of a {cn[v]} {P.JOB}' for v in self.CLASSES},
                  **{f'H_{v}': f'{ab1} of a {cn[v]} {P.JOB}' for v in self.CLASSES},
                  **{k: nm[k] for k in nm if k[0] in 'SC'}}
            n2 = {**{f'A_{v}': f'arrivals of {cn[v]} {P.JOBS}' for v in self.CLASSES},
                  **{f'H_{v}': f'{ab2} of {cn[v]} {P.JOBS}' for v in self.CLASSES},
                  **{k: nm2[k] for k in nm2 if k[0] in 'SC'}}
            loc2 = {**{f'n_{v}': (f'{cn[v]} {P.JOBS} waiting that it can serve', (1, 10)) for v in self.CLASSES},
                    **{f'w_{v}': (f'longest wait of a {cn[v]} {P.JOB} waiting (min)', 'var') for v in self.CLASSES}}
            self.LOCAL2 = list(loc2)
            gen2 = {**{f't2_{k}': (f'time since the last {n1[k]} (min)', (1, 20)) for k in self.KINDS2},
                    **{f'c2_{a}_{b}': (f'{n2[a]} since the last {n1[b]}', (1, 10))
                       for a in self.KINDS2 for b in self.KINDS2 if a != b}}
            self.F2 = {**loc2, **gen2}

    # ------------------------------------------------------------ real state
    def real_init(self, rec):
        P = self.P
        st = rec['state']
        R = {'queues': {k: [dict(c) for c in st[k]] for k in P.STATIONS}, 'next_id': st['next_id'],
             'servers': [None if s is None else {'job': {k: v for k, v in s.items() if k not in ('elapsed', 'total')},
                                                 'start': -s['elapsed'], 'total': s['total']} for s in st['servers']],
             'arrivals': {a['id']: a for a in rec['arrivals']}, 'arr_list': list(rec['arrivals']),
             'service': {k: list(v) for k, v in rec['service'].items()}, 'ptr': {k: 0 for k in rec['service']},
             'today': td.copy_today(st['today']), 'period': rec['period']}
        if self.AB:
            R['patience'] = {str(k): v for k, v in (rec.get('patience') or {}).items()}
        return R

    def to_candidate(self, R, t):
        P = self.P
        out = {'next_id': R['next_id']}
        for k in P.STATIONS:
            out[k] = [dict(c) for c in R['queues'][k]]
        sv = []
        for s in R['servers']:
            if s is None:
                sv.append(None)
                continue
            el = t - s['start']
            if abs(s['total'] - el) < 1e-9:
                el = s['total']
            sv.append({**s['job'], 'elapsed': el, 'total': s['total']})
        out['servers'] = sv
        out['today'] = td.copy_today(R['today'])
        out['today']['clock'] = {**R['today']['clock'], 'minutes': R['period'] * PERIOD_LEN + t}
        return out

    def fixed(self, R):
        out = {'arrivals': [dict(a) for a in R['arr_list']],
               'service': {k: v[R['ptr'][k]:] for k, v in R['service'].items()}}
        if self.AB:
            out['patience'] = dict(R['patience'])
        return out

    def apply(self, R, t, kind, jid, srv):
        P = self.P
        if kind == 'arrive':
            a = R['arrivals'][jid]
            job = {k: v for k, v in a.items() if k != 't'}
            job.update(arr=t, q=t)
            R['queues'][P.STATIONS[0]].append(job)
            R['next_id'] = max(R['next_id'], jid)
            td.arrive(R['today'], t, jid, a.get(P.ATTR) if P.ATTR else None)
        elif kind == 'start':
            q = R['queues'][P.STATIONS[P.STATION_OF[srv - 1]]]
            i = [c['id'] for c in q].index(jid)
            job = q.pop(i)
            k = str(srv)
            R['servers'][srv - 1] = {'job': job, 'start': t, 'total': R['service'][k][R['ptr'][k]]}
            R['ptr'][k] += 1
            td.start(R['today'], t, srv, jid, t - job['q'])
        elif kind == 'balk':                                 # an arrival that leaves at once (never queues)
            a = R['arrivals'][jid]
            R['next_id'] = max(R['next_id'], jid)
            td.arrive(R['today'], t, jid, a.get(P.ATTR) if P.ATTR else None)
            td.abandon(R['today'], t, jid, a.get(P.ATTR) if P.ATTR else None)
        elif kind == 'abandon':
            q = R['queues'][P.STATIONS[0]]
            i = [c['id'] for c in q].index(jid)
            job = q.pop(i)
            td.abandon(R['today'], t, jid, job.get(P.ATTR) if P.ATTR else None)
        else:
            s = R['servers'][srv - 1]
            td.complete(R['today'], t, srv, jid, t - s['start'])
            R['servers'][srv - 1] = None
            nxt = P.NEXT[P.STATION_OF[srv - 1]]
            if nxt is not None:
                R['queues'][P.STATIONS[nxt]].append(dict(s['job'], q=t))

    def ids(self, st):
        return ({k: [c['id'] for c in st.get(k) or []] for k in self.P.STATIONS},
                [None if s is None else s['id'] for s in st['servers']])

    FULL_STATE = False         # set by run_test.py --full-state: compare the times of every waiting job too

    def full_state_diff(self, real, model, t):
        """'' if every waiting job has the same arrival time and queue-entry time (and class) in both states."""
        P = self.P
        fields = ('arr', 'q') + ((P.ATTR,) if P.ATTR else ())
        for k in P.STATIONS:
            mq = {c['id']: c for c in model.get(k) or []}
            for a in real.get(k) or []:
                b = mq.get(a['id'], {})
                for f in fields:
                    va, vb = a.get(f), b.get(f)
                    if isinstance(va, (int, float)) and not isinstance(va, bool):
                        bad = not isinstance(vb, (int, float)) or abs(va - vb) > 1e-4
                    else:
                        bad = va != vb
                    if bad:
                        what = {'arr': 'arrival time', 'q': f'time it joined `{k}`'}.get(f, f)
                        fmt = lambda v: f'{v:.3f}' if isinstance(v, float) else repr(v)  # noqa: E731
                        return (f'state at {t:.3f}: {P.JOB} {a["id"]} waiting in `{k}`, {what}: real {fmt(va)}, '
                                f'model {fmt(vb)}; ')
        return ''

    # ------------------------------------------------------------ features
    def seq(self, today):
        s = [(r[0], 0, 'A') for r in today['arrivals']] + [(r[0], 0, f'C{r[1]}') for r in today['completions']] + \
            [(r[0], 1, f'S{r[1]}') for r in today['starts']]
        if self.AB:
            s += [(r[0], 0, 'H') for r in today.get('abandonments', [])]
        return [(t, k) for t, _, k in sorted(s)]

    def seq2(self, today):
        s = [(r[0], 0, f'A_{r[2]}') for r in today['arrivals']] + \
            [(r[0], 0, f'C{r[1]}') for r in today['completions']] + [(r[0], 1, f'S{r[1]}') for r in today['starts']]
        if self.AB:
            s += [(r[0], 0, f'H_{r[2]}') for r in today.get('abandonments', [])]
        return [(t, k) for t, _, k in sorted(s)]

    def generic(self, seq, t, kinds=None, pre=''):
        kinds = kinds or self.KINDS
        last = {k: None for k in kinds}
        for i, (_, k) in enumerate(seq):
            if k in last:
                last[k] = i
        out = {f't{pre}_{k}': None if last[k] is None else t - seq[last[k]][0] for k in kinds}
        for b in kinds:
            n = dict.fromkeys(kinds, 0)
            for _, k in seq[0 if last[b] is None else last[b] + 1:]:
                if k in n:
                    n[k] += 1
            for a in kinds:
                if a != b:
                    out[f'c{pre}_{a}_{b}'] = n[a]
        return out

    def own(self, today, j, t):
        st = sorted((r[0], r[2]) for r in today['starts'] if r[1] == j)
        done = {r[2]: r[0] for r in today['completions'] if r[1] == j}
        h = [(s, done.get(i)) for s, i in st]
        fin = [x for x in h if x[1] is not None]
        out = {'own_t': None, 'own_n': len(fin), 'own_spell': None}
        if fin:
            out['own_t'] = t - fin[-1][1]
            k = max(i for i, x in enumerate(h) if x[1] is not None)
            sp = h[k][0]
            while k > 0 and h[k - 1][1] is not None and abs(h[k][0] - h[k - 1][1]) < 1e-6:
                k -= 1
                sp = h[k][0]
            out['own_spell'] = fin[-1][1] - sp
        return out

    # ------------------------------------------------------------ one record
    def record(self, sim, rec, rng, params=None):
        P = self.P
        R, out = self.real_init(rec), []
        steps = []
        for e in rec['log']:
            if steps and abs(e[0] - steps[-1][0]) < 1e-9:
                steps[-1][1].append(e)
            else:
                steps.append((e[0], [e]))
        for k, (t, entries) in enumerate(steps):
            t_next = steps[k + 1][0] if k + 1 < len(steps) else PERIOD_LEN
            r_start = {e[3]: e[2] for e in entries if e[1] == 'start'}
            r_dep = {e[2] for e in entries if e[1] == 'depart'}
            r_ab = {e[2] for e in entries if e[1] == 'abandon'}
            # full state (2026-12-11, two-stage arm): a completion or an abandonment at t is run through the model's
            # own event loop. The model starts shortly before t (half the gap to the previous real event, at most
            # 0.01 min), in the real state of that moment, when the previous step matched. Started at t itself, the
            # job would have no service left and the model's start-of-period code would end it instead.
            t0 = t
            if self.FULL_STATE and (r_dep or r_ab) and k > 0 and out and not out[-1]['blame'] \
                    and t - steps[k - 1][0] > 1e-4:
                t0 = t - min((t - steps[k - 1][0]) / 2, 0.01)
            st = self.to_candidate(R, t0)
            fixed = self.fixed(R)
            for e in entries:
                if e[1] != 'start':
                    self.apply(R, *e)
            # decisions: free servers with a job they can serve waiting
            seqn = self.seq(R['today'])
            gen = None
            free = [j for j in range(1, P.N + 1) if R['servers'][j - 1] is None]
            dec = {}
            for j in free:
                q = R['queues'][P.STATIONS[P.STATION_OF[j - 1]]]
                taken = {c for i, c in r_start.items() if i != j}     # taken by another server at this instant
                el = [c for c in q if P.eligible(j, c) and c['id'] not in taken]
                if not el:
                    continue
                if gen is None:
                    gen = self.generic(seqn, t)
                dec[j] = {'server': j, 'n': len(el), 'w': t - min(c['q'] for c in el),
                          **{f'q_{kk}': len(R['queues'][kk]) for kk in P.STATIONS}, 'free': len(free),
                          **self.own(R['today'], j, t), **gen,
                          'queue_ids': [c['id'] for c in sorted(q, key=lambda c: (c['q'], c['id']))],
                          'jobs': {c['id']: (c.get(P.ATTR) if P.ATTR else None, t - c['q']) for c in q}}
            # class-choice decisions: real starts while jobs of two or more classes could be taken
            dec2 = {}
            if self.CLASSES:
                gen2 = None
                for j, x in r_start.items():
                    q = R['queues'][P.STATIONS[P.STATION_OF[j - 1]]]
                    taken = {c for i, c in r_start.items() if i != j}
                    el = [c for c in q if P.eligible(j, c) and c['id'] not in taken]
                    cls = {c['id']: c.get(P.ATTR) for c in q}
                    if len({c.get(P.ATTR) for c in el}) < 2 or x not in cls:
                        continue
                    if gen2 is None:
                        gen2 = self.generic(self.seq2(R['today']), t, self.KINDS2, '2')
                    d2 = {'server': j, 'real': cls[x], 'cls': cls, **gen2}
                    for v in self.CLASSES:
                        ev = [c for c in el if c.get(P.ATTR) == v]
                        d2[f'n_{v}'] = len(ev)
                        d2[f'w_{v}'] = (t - min(c['q'] for c in ev)) if ev else None
                    dec2[j] = d2
            waiting = {c['id'] for k in P.STATIONS for c in R['queues'][k]}      # after the non-start events at t
            gone = {r[2] for r in R['today']['completions']}                     # jobs whose service has ended
            for e in entries:
                if e[1] == 'start':
                    self.apply(R, *e)
            nxt = self.to_candidate(R, t_next)
            res = {'day': rec['day'] + 1, 'period': rec['period'], 'time': t, 'blame': [], 'detail': '',
                   'real_start': r_start, 'model_start': {}, 'dec': dec, 'dec2': dec2}
            try:
                o = sim(td.copy_state(st, P.STATIONS), rec['period'], fixed, rng, params=params, t_start=t0,
                        t_stop=max(t + TOL / 2, t_next - TOL), record=True)
                evs = [tuple(e[:4]) for e in o['events']]
                early = [e for e in evs if e[0] < t - TOL]
                if early:
                    res['blame'].append('timing')
                    res['detail'] += 'model events before this instant: ' + \
                        ', '.join(f'{e[0]:.3f} {e[1]} {P.JOB} {e[2]}' for e in early[:3]) + '; '
                    out.append(res)
                    continue
                now = [e for e in evs if abs(e[0] - t) < TOL]
                later = [e for e in evs if e[0] >= t + TOL]
                m_start = {e[3]: e[2] for e in now if e[1] == 'start'}
                m_dep = {e[2] for e in now if e[1] == 'depart'}
                m_ab = {e[2] for e in now if e[1] == 'abandon'}
                res['model_start'] = m_start
                if m_dep != r_dep:
                    res['blame'].append('timing')
                    res['detail'] += f'completions at this instant: real {sorted(r_dep)}, model {sorted(m_dep)}; '
                    out.append(res)
                    continue
                if self.AB and m_ab != r_ab:
                    res['blame'].append('abandonment')
                    res['detail'] += f'{getattr(P, "ABANDON_PLURAL", "abandonments")} at this instant: real ' \
                                     f'{sorted(r_ab)}, model {sorted(m_ab)}; '
                    out.append(res)
                    continue
                if r_start != m_start and self.FULL_STATE:
                    # full state (two-stage arm): a decision that differs because the model's state is wrong is a
                    # state error, as the event-level replay classifies it: the model starts a job that is not waiting
                    # in the real state, or a server that starts in reality still holds a job whose service has ended
                    bad = [c for c in m_start.values() if c not in waiting]
                    held = [(j, s_['id']) for j, s_ in enumerate(o['state']['servers'], 1)
                            if s_ is not None and s_['id'] in gone and j in r_start and j not in m_start]
                    if bad or held:
                        res['blame'].append('bookkeeping')
                        res['detail'] += (f'state at {t:.3f}: ' + '; '.join(
                            [f'model starts {P.JOB} {c}, which is not waiting in the real state' for c in bad] +
                            [f'{P.SERVER_NAMES[j]} still holds {P.JOB} {c}, whose service has ended' for j, c in held])
                            + '; ')
                        out.append(res)
                        continue
                if r_start != m_start:
                    for j in sorted(set(r_start) | set(m_start)):
                        a, b = r_start.get(j), m_start.get(j)
                        if a == b:
                            continue
                        if a is None or b is None:
                            res['blame'].append('C1')
                        elif a in m_start.values():
                            res['blame'].append('C3')
                        else:
                            res['blame'].append('C2')

                    def show(d):
                        return ', '.join(f'{P.SERVER_NAMES[j]} starts {P.JOB} {c}' for j, c in sorted(d.items())) \
                            or f'no {P.JOB} starts'
                    res['detail'] += f'real: {show(r_start)}; model: {show(m_start)}; '
                if not res['blame'] and later:
                    # a start before the next real event: the server would have started where the real one waited
                    # (start or wait, C1); otherwise a completion or an abandonment at the wrong time
                    k = later[0][1]
                    res['blame'].append('C1' if k == 'start' else 'abandonment' if self.AB and k == 'abandon'
                                        else 'timing')
                    res['detail'] += 'model events before the next real event: ' + \
                        ', '.join(f'{e[0]:.3f} {e[1]} {P.JOB} {e[2]}' for e in later[:3]) + '; '
                if not res['blame']:
                    ms = o['state']
                    if self.ids(ms) != self.ids(nxt):
                        res['blame'].append('bookkeeping')
                        res['detail'] += f'state at {t_next:.3f}: real {self.ids(nxt)}, model {self.ids(ms)}; '
                    else:
                        for j in range(P.N):
                            a, b = nxt['servers'][j], ms['servers'][j]
                            if a is not None:
                                rb = (b['total'] - b['elapsed']) if b and b.get('total') is not None else None
                                if rb is None or abs((a['total'] - a['elapsed']) - rb) > 1e-4:
                                    res['blame'].append('timing')
                                    res['detail'] += f'{P.SERVER_NAMES[j + 1]}: remaining service differs; '
                                    break
                    if not res['blame'] and self.FULL_STATE:
                        # full state (2026-12-11, two-stage arm only): the times of every waiting job as well
                        d = self.full_state_diff(nxt, ms, t_next)
                        if d:
                            res['blame'].append('bookkeeping')
                            res['detail'] += d
            except Exception:
                res['blame'] = ['error']
                res['detail'] = traceback.format_exc(limit=2).strip().splitlines()[-1][:200]
                res['model_start'] = None
            out.append(res)
        return out

    def run(self, sim, records, seed=2026, params=None):
        rng = np.random.default_rng(seed)
        steps = []
        for rec in records:
            steps.extend(self.record(sim, rec, rng, params))
        return self.summarize(steps), steps

    # ------------------------------------------------------------ summary
    def _bin(self, f, v, F=None):
        kind = (F or self.F)[f][1]
        if kind == 'cat':
            return int(v)
        if v is None:
            return -1
        if kind == 'var':
            return sum(v >= e - 1e-9 for e in WAIT_EDGES) - 1
        w, cap = kind
        return min(int(v / w + 1e-9), int(cap / w))

    def _label(self, f, b, F=None):
        kind = (F or self.F)[f][1]
        if kind == 'cat':
            return self.P.SERVER_NAMES[b]
        if b < 0:
            return 'none waiting' if kind == 'var' else 'none today'
        if kind == 'var':
            return f'{WAIT_EDGES[b]} or more' if b == len(WAIT_EDGES) - 1 else f'{WAIT_EDGES[b]}–{WAIT_EDGES[b + 1]}'
        w, cap = kind
        if b == int(cap / w):
            return f'{cap} or more'
        if f in ('n', 'free', 'own_n') or f.startswith(('c_', 'q_', 'c2_', 'n_')):
            return str(b * w) if w == 1 else f'{b * w}–{b * w + w - 1}'
        return f'{b * w}–{(b + 1) * w}'

    def _ok(self, s):
        return not ({'error', 'timing', 'abandonment'} & set(s['blame']))

    def decisions(self, steps):
        rows = []
        for s in steps:
            ok = self._ok(s)
            for j, d in s['dec'].items():
                rows.append({**d, 'day': s['day'], 'real_go': j in s['real_start'],
                             'model_go': None if s['model_start'] is None else j in s['model_start'], 'ok': ok,
                             'c1': ok and s['model_start'] is not None and
                             ((j in s['real_start']) != (j in s['model_start']))})
        return rows

    def decisions2(self, steps):
        rows = []
        for s in steps:
            ok = self._ok(s)
            for j, d in s['dec2'].items():
                m = None
                if s['model_start'] is not None and j in s['model_start']:
                    m = d['cls'].get(s['model_start'][j])
                rows.append({**d, 'day': s['day'], 'model': m, 'ok': ok,
                             'c2': ok and m is not None and m != d['real']})
        return rows

    def best_pairs(self, dec, top=3):
        F = list(self.F)
        B = np.array([[self._bin(f, d[f]) + 1 for f in F] for d in dec], dtype=np.int64)
        R = np.array([d['real_go'] for d in dec], dtype=np.int64)
        H = np.array([d['day'] % 2 for d in dec], dtype=np.int64)
        mx = B.max(0) + 1
        res = []
        for a, b in itertools.combinations(range(len(F)), 2):
            key = B[:, a] * mx[b] + B[:, b]
            K = int(mx[a] * mx[b])
            hit = 0
            for half in (0, 1):
                tr, te = H == half, H != half
                c1 = np.bincount(key[tr], weights=R[tr], minlength=K)
                c0 = np.bincount(key[tr], weights=1 - R[tr], minlength=K)
                default = R[tr].sum() > (1 - R[tr]).sum()
                seen = (c1 + c0) > 0
                pred = np.where(seen, c1 > c0, default)
                hit += int((pred[key[te]] == R[te].astype(bool)).sum())
            res.append((hit / len(dec), F[a], F[b]))
        res.sort(key=lambda x: -x[0])
        return res[:top]

    def best_pairs2(self, dec, top=3):
        """The pair of class-choice quantities whose cells best predict the REAL class taken (majority within
        cells, fitted on odd days and checked on even days and the other way round)."""
        F = list(self.F2)
        V = self.CLASSES
        B = np.array([[self._bin(f, d[f], self.F2) + 1 for f in F] for d in dec], dtype=np.int64)
        Y = np.array([V.index(d['real']) for d in dec], dtype=np.int64)
        H = np.array([d['day'] % 2 for d in dec], dtype=np.int64)
        mx = B.max(0) + 1
        nv = len(V)
        res = []
        for a, b in itertools.combinations(range(len(F)), 2):
            key = B[:, a] * mx[b] + B[:, b]
            K = int(mx[a] * mx[b])
            hit = 0
            for half in (0, 1):
                tr, te = H == half, H != half
                cnt = np.bincount(key[tr] * nv + Y[tr], minlength=K * nv).reshape(K, nv)
                default = int(np.bincount(Y[tr], minlength=nv).argmax())
                pred = np.where(cnt.sum(1) > 0, cnt.argmax(1), default)
                hit += int((pred[key[te]] == Y[te]).sum())
            res.append((hit / len(dec), F[a], F[b]))
        res.sort(key=lambda x: -x[0])
        return res[:top]

    def summarize(self, steps):
        counts = {c: [0, 0] for c in self.COMP}
        examples = {c: [] for c in self.COMP}
        for s in steps:
            for c in ('timing', 'bookkeeping', 'error') + (('abandonment',) if self.AB else ()):
                counts[c][0] += 1
            counts['C1'][0] += len(s['dec'])
            counts['C2'][0] += len(s['real_start'])
            counts['C3'][0] += len(s['real_start'])
            for c in set(s['blame']):
                counts[c][1] += 1
                if len(examples[c]) < (6 if c in ('C1', 'C2') else 3):
                    examples[c].append({'day': s['day'], 'period': s['period'], 'time': s['time'],
                                        'detail': s['detail']})
        stations = {}
        for si, key in enumerate(self.P.STATIONS):
            dec = [d for d in self.decisions(steps) if self.P.STATION_OF[d['server'] - 1] == si]
            mis = sum(d['c1'] for d in dec)
            if not mis:
                continue
            one = {f: {} for f in self.LOCAL}
            for d in dec:
                if not d['ok']:
                    continue
                for f in self.LOCAL:
                    r = one[f].setdefault(self._bin(f, d[f]), [0, 0, 0, 0])
                    r[0] += 1
                    r[1] += d['real_go']
                    r[2] += bool(d['model_go'])
                    r[3] += d['c1']
            pairs = self.best_pairs(dec) if len(dec) > 20 else []
            two = {}
            if pairs:
                _, a, b = pairs[0]
                for d in dec:
                    if not d['ok']:
                        continue
                    c = two.setdefault((self._bin(a, d[a]), self._bin(b, d[b])), [0, 0, 0])
                    c[0] += 1
                    c[1] += d['real_go']
                    c[2] += bool(d['model_go'])
            stations[key] = {'n_dec': len(dec), 'mismatches': mis, 'one': {f: {str(k): v for k, v in sorted(x.items())}
                                                                         for f, x in one.items()},
                             'pairs': pairs, 'two': {f'{a},{b}': v for (a, b), v in sorted(two.items())}}
        # which job: the job taken, by attribute and wait, real and model (steps where both start a job)
        taken = {}
        place = {}
        for s in steps:
            if s['model_start'] is None or 'timing' in s['blame']:
                continue
            for j, d in s['dec'].items():
                for who, st in (('real', s['real_start']), ('model', s['model_start'])):
                    c = st.get(j)
                    if c is None or c not in d['jobs']:
                        continue
                    if d['n'] > 1:
                        att, w = d['jobs'][c]
                        key = (str(att) if self.P.ATTR_VALUES else '', min(int(w // 10), 6))
                        taken.setdefault(key, [0, 0])[who == 'model'] += 1
                        pl = d['queue_ids'].index(c) + 1
                        place.setdefault(min(pl, 10), [0, 0])[who == 'model'] += 1
        out = {'n_steps': len(steps), 'n_mismatch_steps': sum(1 for s in steps if s['blame']), 'counts': counts,
               'stations': stations,
               'taken': {f'{a}|{b}': v for (a, b), v in sorted(taken.items())},
               'place': {str(k): v for k, v in sorted(place.items())}, 'examples': examples}
        if self.CLASSES:
            out['classes'] = self.summarize2(steps)
        return out

    def summarize2(self, steps):
        """Class-choice tables for each station whose class choices have mismatches."""
        out = {}
        alld = self.decisions2(steps)
        for si, key in enumerate(self.P.STATIONS):
            dec = [d for d in alld if self.P.STATION_OF[d['server'] - 1] == si]
            if sum(d['c2'] for d in dec):
                out[key] = self.summarize2_station(dec)
        return out

    def summarize2_station(self, dec):
        V = self.CLASSES
        mis = sum(d['c2'] for d in dec)
        res = {'n_dec': len(dec), 'mismatches': mis, 'one': {}, 'pairs': [], 'two': {}}

        def cell(c, d):
            c[0] += 1
            c[1 + V.index(d['real'])] += 1
            if d['model'] is not None:
                c[1 + len(V) + V.index(d['model'])] += 1
            c[-1] += d['c2']
        one = {f: {} for f in self.LOCAL2}
        for d in dec:
            if d['ok']:
                for f in self.LOCAL2:
                    cell(one[f].setdefault(self._bin(f, d[f], self.F2), [0] * (2 + 2 * len(V))), d)
        pairs = self.best_pairs2(dec) if len(dec) > 20 else []
        two = {}
        if pairs:
            _, a, b = pairs[0]
            for d in dec:
                if d['ok']:
                    cell(two.setdefault((self._bin(a, d[a], self.F2), self._bin(b, d[b], self.F2)),
                                        [0] * (2 + 2 * len(V))), d)
        res.update(one={f: {str(k): v for k, v in sorted(x.items())} for f, x in one.items()}, pairs=pairs,
                   two={f'{a},{b}': v for (a, b), v in sorted(two.items())})
        return res

    def to_markdown(self, summ, tables=True):
        P = self.P

        def bold(m):
            return f'**{m}**' if m else '0'

        md = '### Part 1. Logic: step replay\n\n'
        md += (f"Every instant with a real event was replayed: the simulator was started in the recorded state just "
               f"before it, with the recorded inputs, and run to the next recorded event. Steps: {summ['n_steps']}; "
               f"steps with a mismatch: {summ['n_mismatch_steps']}.\n\n| Component | Checked | Mismatches |\n|---|---|---|\n")
        names = {'C1': 'C1 start or wait', 'C2': f'C2 which {P.JOB}', 'C3': 'C3 which server', 'timing': 'timing',
                 'bookkeeping': 'state bookkeeping', 'error': 'error',
                 'abandonment': getattr(P, 'ABANDON_PLURAL', 'abandonments')}
        for c in self.COMP:
            n, m = summ['counts'][c]
            if c == 'error' and not m:
                continue
            md += (f"| {names[c]} | {n}{' (steps)' if c in ('timing', 'bookkeeping', 'error', 'abandonment') else ''}"
                   f" | {bold(m)} |\n")
        md += (f'\nC1 counts decisions: a server free at the instant (after the completions at it) while one of the '
               f'{P.JOBS} it can serve waits at its station, not taken by another server at that instant ({P.JOBS} arriving at the instant included). C2 and C3 count the '
               f'real starts. Timing and bookkeeping are checked only in steps where every decision matched.\n')
        if self.AB:
            md += (f'{names["abandonment"].capitalize()} are checked in every step: with the recorded patience, the '
                   f'simulator must let exactly the recorded {P.JOBS} leave the queue at the instant.\n')
        if tables:     # the tables by quantities of the state (not in the staged arm's reports)
            for key, S in summ['stations'].items():
                servers = ', '.join(P.SERVER_NAMES[j + 1] for j in range(P.N) if P.STATIONS[P.STATION_OF[j]] == key)
                md += (f'\n**C1 start or wait at {key} ({servers}): how often the free server started one of the '
                       f'{P.JOBS} it could serve** ({S["n_dec"]} decisions, {S["mismatches"]} mismatches), by '
                       f'quantities of the deciding server and its station\n')
                for f, rows in S['one'].items():
                    if f == 'server' and len(rows) < 2:
                        continue
                    md += (f'\n| {self.F[f][0]} | Decisions | Real starts | Model starts | Mismatches |\n'
                           '|---|---|---|---|---|\n')
                    for k, (n, r, m, x) in rows.items():
                        md += f'| {self._label(f, int(k))} | {n} | {r} | {m} | {bold(x)} |\n'
                if S['pairs']:
                    acc, a, b = S['pairs'][0]
                    md += (f"\n**C1 at {key} by two quantities.** Of all pairs of these quantities and of generic "
                           f"quantities of the day so far (time since the last event of each kind; number of events of "
                           f"one kind since the last of another), **{self.F[a][0]}** and **{self.F[b][0]}** together "
                           f"predict the real decisions best ({acc:.1%} on days not used to fit the cells; next: " +
                           '; '.join(f'{self.F[x][0]} and {self.F[y][0]} {ac:.1%}' for ac, x, y in S['pairs'][1:]) +
                           '). Each cell: real starts / decisions, and model starts if different.\n\n')
                    cells = {tuple(map(int, k.split(','))): v for k, v in S['two'].items()}
                    A, B = sorted({k[0] for k in cells}), sorted({k[1] for k in cells})
                    if len(B) > len(A):
                        A, B, cells, a, b = B, A, {(y, x): v for (x, y), v in cells.items()}, b, a
                    md += f'| {self.F[a][0]} \\ {self.F[b][0]} | ' + ' | '.join(self._label(b, x) for x in B) +                     ' |\n|' + '---|' * (len(B) + 1) + '\n'
                    for x in A:
                        row = []
                        for y in B:
                            v = cells.get((x, y))
                            row.append('' if v is None else f'{v[1]}/{v[0]}' + (f' (model **{v[2]}**)' if v[2] != v[1] else ''))
                        md += f'| {self._label(a, x)} | ' + ' | '.join(row) + ' |\n'
            if summ['counts']['C2'][1]:
                if self.CLASSES:
                    md += self.markdown2(summ)
                else:
                    md += (f'\n**C2 which {P.JOB}: the {P.JOB} taken** when two or more could be taken, by '
                           f"{('its ' + P.ATTR + ' and ') if P.ATTR_VALUES else ''}its wait so far "
                           '(steps without a timing mismatch)\n\n'
                           f"| {(P.ATTR + ' | ') if P.ATTR_VALUES else ''}Wait (min) | Real | Model |\n|---|---|---|"
                           + ('---|' if P.ATTR_VALUES else '') + '\n')
                    for k, (r, m) in summ['taken'].items():
                        a, w = k.split('|')
                        w = int(w)
                        lab = f'{10 * w}–{10 * w + 10}' if w < 6 else '60 or more'
                        md += (f'| {a} ' if P.ATTR_VALUES else '') + f'| {lab} | {r} | {bold(m) if m != r else m} |\n'
                md += (f'\nPlace in the station queue (by the time the {P.JOB} joined it; 1 = joined first) of the {P.JOB}'
                       ' taken:\n\n| Place | Real | Model |\n|---|---|---|\n')
                for k, (r, m) in summ['place'].items():
                    md += f"| {k if k != '10' else '10 or later'} | {r} | {m} |\n"
        ex = [(c, e) for c in self.COMP for e in summ['examples'][c]]
        if ex:
            md += (f'\n**Example mismatches** (time in minutes from the period start; {P.JOB} ids as in events.csv)\n\n'
                   '| Component | Day | Period | Time | What differed |\n|---|---|---|---|---|\n')
            for c, e in ex:
                md += f"| {names[c]} | {e['day']} | {e['period']} | {e['time']:.3f} | {e['detail'].rstrip('; ')} |\n"
        return md

    def markdown2(self, summ):
        P = self.P
        md = ''
        for key, S in summ['classes'].items():
            servers = ', '.join(P.SERVER_NAMES[j + 1] for j in range(P.N) if P.STATIONS[P.STATION_OF[j]] == key)
            md += self.markdown2_station(S, key, servers)
        return md

    def markdown2_station(self, S, key, servers):
        P, V = self.P, self.CLASSES
        cn = self.CN
        order = ' / '.join(cn[v] for v in V)

        def fmt(c):
            real = '/'.join(str(x) for x in c[1:1 + len(V)])
            model = '/'.join(str(x) for x in c[1 + len(V):1 + 2 * len(V)])
            return real, model

        md = (f'\n**C2 which {P.JOB} at {key} ({servers}): the class of the {P.JOB} taken when {P.JOBS} of two or '
              f'more classes could be taken** ({S["n_dec"]} decisions, {S["mismatches"]} with a different class in '
              f'the model), by the {P.JOBS} of each class waiting. Counts are given in the order {order}.\n')
        for f, rows in S['one'].items():
            md += (f'\n| {self.F2[f][0]} | Decisions | Real: class taken | Model: class taken | Mismatches |\n'
                   '|---|---|---|---|---|\n')
            for k, c in rows.items():
                real, model = fmt(c)
                md += f'| {self._label(f, int(k), self.F2)} | {c[0]} | {real} | {model} | {"**" + str(c[-1]) + "**" if c[-1] else 0} |\n'
        if S['pairs']:
            acc, a, b = S['pairs'][0]
            md += (f"\n**C2 at {key} by two quantities.** Of all pairs of these quantities and of generic quantities of the day "
                   f"so far (arrivals {('and ' + getattr(P, 'ABANDON_PLURAL', 'abandonments') + ' ') if self.AB else ''}"
                   f"counted by class), **{self.F2[a][0]}** and **{self.F2[b][0]}** together predict the real class "
                   f"taken best ({acc:.1%} on days not used to fit the cells; next: " +
                   '; '.join(f'{self.F2[x][0]} and {self.F2[y][0]} {ac:.1%}' for ac, x, y in S['pairs'][1:]) +
                   f'). Each cell: real class taken ({order}), and the model\'s if different.\n\n')
            cells = {tuple(map(int, k.split(','))): v for k, v in S['two'].items()}
            A, B = sorted({k[0] for k in cells}), sorted({k[1] for k in cells})
            if len(B) > len(A):
                A, B, cells, a, b = B, A, {(y, x): v for (x, y), v in cells.items()}, b, a
            md += f'| {self.F2[a][0]} \\ {self.F2[b][0]} | ' + ' | '.join(self._label(b, x, self.F2) for x in B) + \
                ' |\n|' + '---|' * (len(B) + 1) + '\n'
            for x in A:
                row = []
                for y in B:
                    c = cells.get((x, y))
                    if c is None:
                        row.append('')
                        continue
                    real, model = fmt(c)
                    row.append(real + (f' (model **{model}**)' if model != real else ''))
                md += f'| {self._label(a, x, self.F2)} | ' + ' | '.join(row) + ' |\n'
        return md
