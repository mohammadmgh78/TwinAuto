"""Step replay of one model with two diagnoses side by side (logic-detection check, 2026-12-07).

    python -I logic_check/diagnose.py <problem> <model folder> <out.pkl>

current: the labels of common/replay.py now (C1, C2, C3, timing, abandonment, bookkeeping, error).
new:     every mismatch is a pair (real event, model event; either may be none) and is put on one source:
         trigger (clock: an activity / patience / timer ends at another time; rule: a decision event fires or not),
         entity (who may take part; who is chosen; which resource), code (events and entities agree but the state
         written afterwards differs, every attribute compared).
         Order inside a step: clocks at the instant, then the decision events (with the eligibility check when one
         side is empty), then model events before the next real event, then the state just before it.
Also keeps the decision points (features, real and model outcome) for the second-level analysis (kind of error).
"""
import importlib.util
import os
import pickle
import sys
import time
import traceback
import types
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COMMON = HERE.parent / 'common'
_eng = types.ModuleType('engine')
_eng.__path__ = [str(COMMON)]
sys.modules['engine'] = _eng
sys.path.insert(0, str(COMMON))
from replay import Replay, PERIOD_LEN, TOL  # noqa: E402,F401
from engine import today as td  # noqa: E402

EPS_END = 1e-6


def _key(c):
    return tuple(sorted((a, round(v, 6) if isinstance(v, float) else v) for a, v in c.items()))


class DiagReplay(Replay):
    def __init__(self, P, model_eligible):
        super().__init__(P)
        self.meli = model_eligible

    def full(self, st):
        """Queues with every attribute of every job, and the job on each server."""
        return ({k: [_key(c) for c in st.get(k) or []] for k in self.P.STATIONS},
                [None if s is None else s['id'] for s in st['servers']])

    def m_eligible(self, j, job):
        try:
            return bool(self.meli(j, job))
        except Exception:
            return True

    def rows_at(self, R, t, seqn):
        """Decision features of every free server with a job it can serve waiting (truth eligibility), at time t."""
        P = self.P
        free = [j for j in range(1, P.N + 1) if R['servers'][j - 1] is None]
        out, gen = {}, None
        for j in free:
            q = R['queues'][P.STATIONS[P.STATION_OF[j - 1]]]
            el = [c for c in q if P.eligible(j, c)]
            if not el:
                continue
            if gen is None:
                gen = self.generic(seqn, t)
            out[j] = {'server': j, 'n': len(el), 'w': t - min(c['q'] for c in el),
                      **{f'q_{kk}': len(R['queues'][kk]) for kk in P.STATIONS}, 'free': len(free),
                      **self.own(R['today'], j, t), **gen}
        return out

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
            st = self.to_candidate(R, t)
            fixed = self.fixed(R)
            r_start = {e[3]: e[2] for e in entries if e[1] == 'start'}
            r_dep = {e[2] for e in entries if e[1] == 'depart'}
            r_ab = {e[2] for e in entries if e[1] == 'abandon'}
            for e in entries:
                if e[1] != 'start':
                    self.apply(R, *e)
            jobs = {c['id']: c for kk in P.STATIONS for c in R['queues'][kk]}
            seqn = self.seq(R['today'])
            dec = {}
            free = [j for j in range(1, P.N + 1) if R['servers'][j - 1] is None]
            gen = None
            for j in free:
                q = R['queues'][P.STATIONS[P.STATION_OF[j - 1]]]
                taken = {c for i, c in r_start.items() if i != j}
                el = [c for c in q if P.eligible(j, c) and c['id'] not in taken]
                if not el:
                    continue
                if gen is None:
                    gen = self.generic(seqn, t)
                dec[j] = {'server': j, 'n': len(el), 'w': t - min(c['q'] for c in el),
                          **{f'q_{kk}': len(R['queues'][kk]) for kk in P.STATIONS}, 'free': len(free),
                          **self.own(R['today'], j, t), **gen}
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
            for e in entries:
                if e[1] == 'start':
                    self.apply(R, *e)
            nxt = self.to_candidate(R, t_next)
            res = {'day': rec['day'] + 1, 'period': rec['period'], 'time': t, 't_next': t_next, 'blame': [],
                   'new': [], 'detail': '', 'real_start': r_start, 'model_start': {}, 'model_later': {},
                   'dec': dec, 'dec2': dec2, 'end': {}}
            try:
                o = sim(td.copy_state(st, P.STATIONS), rec['period'], fixed, rng, params=params, t_start=t,
                        t_stop=max(t + TOL / 2, t_next - TOL), record=True)
                evs = [tuple(e[:4]) for e in o['events']]
                now = [e for e in evs if abs(e[0] - t) < TOL]
                later = [e for e in evs if e[0] >= t + TOL]
                m_start = {e[3]: e[2] for e in now if e[1] == 'start'}
                m_dep = {e[2] for e in now if e[1] == 'depart'}
                m_ab = {e[2] for e in now if e[1] == 'abandon'}
                res['model_start'] = m_start
                res['model_later'] = {e[3]: e[0] for e in later if e[1] == 'start'}
                for j, d2 in dec2.items():
                    d2['model'] = d2['cls'].get(m_start[j]) if j in m_start else None
                # ---------------- current labels (as in common/replay.py)
                cur = []
                if m_dep != r_dep:
                    cur.append('timing')
                elif self.AB and m_ab != r_ab:
                    cur.append('abandonment')
                else:
                    if r_start != m_start:
                        for j in sorted(set(r_start) | set(m_start)):
                            a, b = r_start.get(j), m_start.get(j)
                            if a == b:
                                continue
                            if a is None or b is None:
                                cur.append('C1')
                            elif a in m_start.values():
                                cur.append('C3')
                            else:
                                cur.append('C2')
                    if not cur and later:
                        kk = later[0][1]
                        cur.append('C1' if kk == 'start' else 'abandonment' if self.AB and kk == 'abandon'
                                   else 'timing')
                    if not cur:
                        ms = o['state']
                        if self.ids(ms) != self.ids(nxt):
                            cur.append('bookkeeping')
                        else:
                            for j in range(P.N):
                                a, b = nxt['servers'][j], ms['servers'][j]
                                if a is not None:
                                    rb = (b['total'] - b['elapsed']) if b and b.get('total') is not None else None
                                    if rb is None or abs((a['total'] - a['elapsed']) - rb) > 1e-4:
                                        cur.append('timing')
                                        break
                res['blame'] = cur
                # ---------------- new diagnosis: trigger / entity / code
                new = []
                if m_dep != r_dep or (self.AB and m_ab != r_ab):
                    new.append(('trigger', 'clock'))
                else:
                    for j in sorted(set(r_start) | set(m_start)):
                        a, b = r_start.get(j), m_start.get(j)
                        if a == b:
                            continue
                        if a is not None and b is not None:
                            new.append(('entity', 'which resource' if a in m_start.values() else 'who is chosen'))
                        elif b is not None:          # the model starts b on j; in reality j starts nothing
                            jb = jobs.get(b)
                            if b in r_start.values():
                                new.append(('entity', 'which resource'))
                            elif jb is not None and not P.eligible(j, jb):
                                new.append(('entity', 'who may'))
                            else:
                                new.append(('trigger', 'rule'))
                        else:                        # in reality j starts a; the model's j starts nothing
                            ja = jobs.get(a)
                            if a in m_start.values():
                                new.append(('entity', 'which resource'))
                            elif ja is not None and not self.m_eligible(j, ja):
                                new.append(('entity', 'who may'))
                            else:
                                new.append(('trigger', 'rule'))
                    if not new and later:
                        e = later[0]
                        if e[1] == 'start':
                            j, jb = e[3], None
                            for kk in P.STATIONS:
                                for c in nxt.get(kk) or []:
                                    if c['id'] == e[2]:
                                        jb = c
                            if jb is not None and not P.eligible(j, jb):
                                new.append(('entity', 'who may'))
                            else:
                                new.append(('trigger', 'rule'))
                        else:
                            new.append(('trigger', 'clock'))
                    if not new:
                        ms = o['state']
                        if self.full(ms) != self.full(nxt):
                            new.append(('code', 'state'))
                        else:
                            for j in range(P.N):
                                a, b = nxt['servers'][j], ms['servers'][j]
                                if a is not None:
                                    rb = (b['total'] - b['elapsed']) if b and b.get('total') is not None else None
                                    if rb is None or abs((a['total'] - a['elapsed']) - rb) > 1e-4:
                                        new.append(('trigger', 'clock'))
                                        break
                res['new'] = new
                # decision points at the end of the interval: the real system waited through it
                if not any(s == ('trigger', 'clock') for s in new):
                    res['end'] = self.rows_at(R, t_next - EPS_END, self.seq(R['today']))
            except Exception:
                res['blame'] = ['error']
                res['new'] = [('error', 'error')]
                res['detail'] = traceback.format_exc(limit=2).strip().splitlines()[-1][:200]
                res['model_start'] = None
            out.append(res)
        return out


def load(folder):
    folder = Path(folder).resolve()
    sys.path.insert(0, str(folder / 'sim'))
    spec = importlib.util.spec_from_file_location('cand_sim', folder / 'sim' / 'simulator.py')
    mod = importlib.util.module_from_spec(spec)
    cwd = os.getcwd()
    os.chdir(folder)
    try:
        spec.loader.exec_module(mod)
    finally:
        os.chdir(cwd)
    return mod


def main():
    p, folder, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    pdir = HERE.parent / 'problems' / p
    sys.path.insert(0, str(pdir))
    import problem as P
    with open(pdir / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    mod = load(folder)
    meli = getattr(getattr(mod, 'Problem', None), 'eligible', None) or P.eligible
    RP = DiagReplay(P, meli)
    rng = np.random.default_rng(2026)
    t0 = time.time()
    cwd = os.getcwd()
    os.chdir(folder.resolve())
    try:
        steps = []
        for rec in data['repair']:
            steps.extend(RP.record(mod.simulate_period, rec, rng))
    finally:
        os.chdir(cwd)
    sec = time.time() - t0
    # compact: drop per-step class dicts
    for s in steps:
        for d in s['dec2'].values():
            d.pop('cls', None)
    with open(out, 'wb') as f:
        pickle.dump({'problem': p, 'steps': steps, 'seconds': sec, 'classes': RP.CLASSES,
                     'F': list(RP.F), 'F2': list(getattr(RP, 'F2', {}))}, f)
    print(f'{folder.name}: {len(steps)} steps in {sec:.1f} s')


if __name__ == '__main__':
    main()
