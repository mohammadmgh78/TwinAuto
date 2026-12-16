"""Step replay (token replay) of a candidate P01 simulator against the real event log.

For every group of real events at one instant, the real state just before it is rebuilt from the
log. The candidate is hot-started in that state with the real inputs and run until the next real
event. Its decisions at that instant, any events before the next real event, and the state it
reaches are compared with the real ones. Each mismatch is blamed on one component of the logic.

Candidate interface (see the builder's CLAUDE.md):
    simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=30.0, record=False)
    with record=True returning 'events' [(time, event, customer, server 1|2|None)] and 'state'.

Real records (history.pkl): 'state' at the period start, 'arrivals' (times), 'service' (requirements
in order of service start), 'log' [(time, kind, customer, server 0|1|None)], 'day', 'period'.
Customer ids: arrivals 0, 1, ...; queue at the period start -1, -2, ...; in service -100 (S1), -101 (S2).
"""
import copy
import traceback

import numpy as np

PERIOD_LEN = 30.0
TOL = 1e-6
EPS = 1e-9   # remaining service within EPS of zero is rounding: the state is sent with elapsed = total
COMPONENTS = ('L1', 'L2', 'L3', 'L4', 'timing', 'bookkeeping', 'error')
NAMES = {'L1': 'L1 admission', 'L2': 'L2 queue discipline', 'L3': 'L3 Server 1', 'L4': 'L4 Server 2',
         'timing': 'timing', 'bookkeeping': 'state bookkeeping', 'error': 'error'}


# ---------------------------------------------------------------- the real system, step by step

class RealState:
    def __init__(self, rec):
        st = rec['state']
        self.queue = [(-(i + 1), a) for i, a in enumerate(st['queue'])]       # (cid, arrival time)
        self.servers = []                                                       # (cid, arr, start, elapsed0, total)
        for j, s in enumerate(st['servers']):
            self.servers.append(None if s is None else (-(100 + j), s['arr'], 0.0, s['elapsed'], s['total']))
        self.arrivals = list(rec['arrivals'])
        self.service = list(rec['service'])
        self.svc_ptr = 0

    def n_system(self):
        return len(self.queue) + sum(s is not None for s in self.servers)

    def to_candidate(self, t):
        """The state at time t in the candidate's format, with ids."""
        servers, ids = [], []
        for s in self.servers:
            if s is None:
                servers.append(None)
                ids.append(None)
            else:
                cid, arr, start, e0, total = s
                elapsed = e0 + (t - start)
                if abs(total - elapsed) < EPS:
                    elapsed = total
                servers.append({'arr': arr, 'elapsed': elapsed, 'total': total})
                ids.append(cid)
        return {'queue': [a for _, a in self.queue], 'servers': servers,
                'ids': {'queue': [c for c, _ in self.queue], 'servers': ids}}

    def apply(self, t, kind, cid, srv):
        if kind == 'arrive':
            self.queue.append((cid, self.arrivals[cid]))
        elif kind == 'start':
            pos = [c for c, _ in self.queue].index(cid)
            c, arr = self.queue.pop(pos)
            self.servers[srv] = (c, arr, t, 0.0, self.service[self.svc_ptr])
            self.svc_ptr += 1
        elif kind == 'depart':
            self.servers[srv] = None
        # 'balk' changes nothing


def group_steps(log):
    """Group the real log into steps: all entries at one instant."""
    steps = []
    for t, kind, cid, srv in (e[:4] for e in log):
        if steps and abs(t - steps[-1][0]) < 1e-9:
            steps[-1][1].append((t, kind, cid, srv))
        else:
            steps.append((t, [(t, kind, cid, srv)]))
    return steps


def decisions(entries, server_base):
    """From the entries of one instant: arrivals' outcome, each server's start, departures."""
    adm, start, dep = {}, [None, None], set()
    for _, kind, cid, srv in entries:
        if kind == 'arrive':
            adm[cid] = 'admit'
        elif kind == 'balk':
            adm[cid] = 'balk'
        elif kind == 'start':
            start[srv - server_base] = cid
        elif kind == 'depart':
            dep.add(cid)
    return adm, start, dep


def cname(c):
    return f'customer {c}'


# ---------------------------------------------------------------- replay

def replay_record(sim, rec, rng, params=None):
    """Replay one period. Returns a list of step results."""
    real = RealState(rec)
    steps = group_steps(rec['log'])
    out = []
    for k, (t, entries) in enumerate(steps):
        t_next = steps[k + 1][0] if k + 1 < len(steps) else PERIOD_LEN
        cand_state = real.to_candidate(t)
        fixed = {'arrivals': list(real.arrivals), 'service': real.service[real.svc_ptr:]}
        n_before, w_before = real.n_system(), len(real.queue)
        idle_before = [s is None for s in real.servers]

        # the real step
        r_adm, r_start, r_dep = decisions(entries, 0)
        for e in entries:
            real.apply(*e)
        real_next = real.to_candidate(t_next)

        # what each component saw (real step): servers idle after this instant's departures
        free_after_dep = [idle_before[j] or any(e[1] == 'depart' and e[3] == j for e in entries) for j in (0, 1)]
        w_after_trigger = w_before + sum(1 for v in r_adm.values() if v == 'admit')
        w_seen = [w_after_trigger, w_after_trigger - (1 if r_start[0] is not None else 0)]

        res = {'day': rec['day'] + 1, 'period': rec['period'], 'time': round(t, 4), 'n_before': n_before,
               'w_before': w_before, 'w_s1': w_seen[0], 'w_s2': w_seen[1],
               'free_s1': free_after_dep[0], 'free_s2': free_after_dep[1],
               'real_adm': r_adm, 'real_start': r_start, 'blame': [], 'detail': ''}
        try:
            # stop just before the next real event, so rounding in computed event times cannot let the
            # model process that event inside this step
            t_stop = max(t + TOL / 2, t_next - TOL)
            o = sim(copy.deepcopy(cand_state), rec['period'], fixed, rng, params=params,
                    t_start=t, t_stop=t_stop, record=True)
            evs = list(o['events'])
            now = [e for e in evs if abs(e[0] - t) < TOL]
            later = [e for e in evs if e[0] >= t + TOL]
            m_adm, m_start, m_dep = decisions([(e[0], e[1], e[2], e[3]) for e in now], 1)
            res.update(model_adm=m_adm, model_start=m_start)
            # (0) the triggering departures must happen first; if they do not, the decisions that
            # follow are consequences, not the cause
            if m_dep != r_dep:
                res['blame'].append('timing')
                res['detail'] += f'departures at this instant: real {sorted(r_dep)}, model {sorted(m_dep)}; '
                out.append(res)
                continue
            # (a) decisions
            for cid, d in r_adm.items():
                if m_adm.get(cid) != d:
                    res['blame'].append('L1')
                    res['detail'] += f'{cname(cid)}: real {d}, model {m_adm.get(cid, "no event")}; '
            for j in (0, 1):
                if r_start[j] != m_start[j]:
                    if r_start[j] is not None and m_start[j] is not None:
                        res['blame'].append('L2')
                    else:
                        res['blame'].append('L3' if j == 0 else 'L4')
                    rs = f'starts {cname(r_start[j])}' if r_start[j] is not None else 'stays idle'
                    ms = f'starts {cname(m_start[j])}' if m_start[j] is not None else 'stays idle'
                    res['detail'] += f'Server {j + 1}: real {rs}, model {ms}; '
            if not res['blame']:
                # (b) departures at this instant and events before the next real event
                if m_dep != r_dep:
                    res['blame'].append('timing')
                    res['detail'] += f'departures at this instant: real {sorted(r_dep)}, model {sorted(m_dep)}; '
                elif later:
                    res['blame'].append('timing')
                    res['detail'] += 'model events before the next real event: ' + \
                        ', '.join(f'{e[0]:.3f} {e[1]} {cname(e[2])}' for e in later[:3]) + '; '
            if not res['blame']:
                # (c) the state just before the next real event
                ms = o['state']
                ids = ms.get('ids', {})
                if list(ids.get('queue', [])) != real_next['ids']['queue'] or \
                        list(ids.get('servers', [])) != real_next['ids']['servers']:
                    res['blame'].append('bookkeeping')
                    res['detail'] += (f"state at {t_next:.3f}: real queue {real_next['ids']['queue']} servers "
                                      f"{real_next['ids']['servers']}, model queue {ids.get('queue')} servers "
                                      f"{ids.get('servers')}; ")
                else:
                    for j in (0, 1):
                        a, b = real_next['servers'][j], ms['servers'][j]
                        if (a is None) != (b is None):
                            res['blame'].append('bookkeeping')
                            break
                        if a is not None:
                            ra = a['total'] - a['elapsed']
                            rb = (b['total'] - b['elapsed']) if b.get('total') is not None else None
                            if rb is None or abs(ra - rb) > 1e-4:
                                res['blame'].append('timing')
                                res['detail'] += f'Server {j + 1} remaining service: real {ra:.3f}, model {rb}; '
                                break
        except Exception:
            res['blame'] = ['error']
            res['detail'] = traceback.format_exc(limit=2).strip().splitlines()[-1][:200]
            res.update(model_adm={}, model_start=[None, None])
        out.append(res)
    return out


def replay(sim, records, seed=2026, params=None):
    rng = np.random.default_rng(seed)
    steps = []
    for rec in records:
        steps.extend(replay_record(sim, rec, rng, params))
    return summarize(steps), steps


# ---------------------------------------------------------------- summary

def summarize(steps):
    n_steps = len(steps)
    counts = {c: [0, 0] for c in COMPONENTS}  # decisions, mismatches
    examples = {c: [] for c in COMPONENTS}
    where = {'L1': {}, 'L3': {}, 'L4': {}}
    for s in steps:
        ok = 'error' not in s['blame']
        for cid, d in s['real_adm'].items():
            counts['L1'][0] += 1
            md = s.get('model_adm', {}).get(cid)
            row = where['L1'].setdefault(s['n_before'], [0, 0, 0, 0])
            row[0] += 1
            row[1] += d == 'admit'
            row[2] += md == 'admit'
            row[3] += ok and md != d
        for j, comp, w in ((0, 'L3', s['w_s1']), (1, 'L4', s['w_s2'])):
            if s['free_s1' if j == 0 else 'free_s2']:
                counts[comp][0] += 1
                rs, ms = s['real_start'][j], s.get('model_start', [None, None])[j]
                row = where[comp].setdefault(w, [0, 0, 0, 0])
                row[0] += 1
                row[1] += rs is not None
                row[2] += ms is not None
                row[3] += ok and ((rs is None) != (ms is None))
            if s['real_start'][j] is not None and s.get('model_start', [None, None])[j] is not None:
                counts['L2'][0] += 1
        for c in ('timing', 'bookkeeping', 'error'):
            counts[c][0] += 1
        for c in set(s['blame']):
            counts[c][1] += 1
            if len(examples[c]) < 3:
                examples[c].append({k: s[k] for k in ('day', 'period', 'time', 'n_before', 'w_before', 'detail')})
    return {'n_steps': n_steps, 'n_mismatch_steps': sum(1 for s in steps if s['blame']),
            'counts': counts, 'where': {c: {str(k): v for k, v in sorted(d.items())} for c, d in where.items()},
            'examples': examples}


def to_markdown(summ):
    md = '### Part 1. Logic: step replay\n\n'
    md += (f"Every instant with a real event was replayed: the simulator was started in the recorded state just "
           f"before it, with the recorded inputs, and run to the next recorded event. Steps: {summ['n_steps']}; "
           f"steps with a mismatch: {summ['n_mismatch_steps']}.\n\n")
    md += '| Component | Decisions checked | Mismatches |\n|---|---|---|\n'
    for c in COMPONENTS:
        n, m = summ['counts'][c]
        if c == 'error' and m == 0:
            continue
        label = 'steps checked' if c in ('timing', 'bookkeeping', 'error') else ''
        md += f"| {NAMES[c]} | {n}{' (' + label + ')' if label else ''} | {'**' + str(m) + '**' if m else 0} |\n"
    md += ('\nTiming and state bookkeeping are checked only in steps where every decision matched. '
           'Queue discipline (L2) is checked whenever both the real and the simulated server started someone.\n')
    heads = {'L1': ('L1 admission, by number in system before the arrival', 'In system', 'Real admits',
                    'Model admits'),
             'L3': ('L3 Server 1, by number waiting when it decided (Server 1 idle)', 'Waiting', 'Real starts',
                    'Model starts'),
             'L4': ('L4 Server 2, by number waiting when it decided (Server 2 idle)', 'Waiting', 'Real starts',
                    'Model starts')}
    for c, (title, col, a, b) in heads.items():
        rows = summ['where'][c]
        if not rows:
            continue
        md += f'\n**{title}**\n\n| {col} | Decisions | {a} | {b} | Mismatches |\n|---|---|---|---|---|\n'
        for k, (n, ra, ma, mm) in rows.items():
            md += f"| {k} | {n} | {ra} | {ma} | {'**' + str(mm) + '**' if mm else 0} |\n"
    ex = [(c, e) for c in COMPONENTS for e in summ['examples'][c]]
    if ex:
        md += '\n**Example mismatches** (day, period, time in minutes from the period start; ids as in events.csv)\n\n'
        md += '| Component | Day | Period | Time | In system before | Waiting before | What differed |\n|---|---|---|---|---|---|---|\n'
        for c, e in ex:
            md += (f"| {NAMES[c]} | {e['day']} | {e['period']} | {e['time']:.3f} | {e['n_before']} | "
                   f"{e['w_before']} | {e['detail'].rstrip('; ')} |\n")
    return md
