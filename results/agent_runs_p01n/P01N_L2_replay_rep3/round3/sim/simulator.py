"""Discrete-event simulation of the two-server help desk.

Built from the System description in builder/CLAUDE.md. All randomness comes
from the numpy Generator passed in as `rng`. Parameters come from fit() or from
sim/params.json, which is loaded once at import.
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

CAPACITY = 8          # max customers in system (queue + service)
S2_THRESHOLD = 3      # Server 2 starts only if at least this many are waiting

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


class _Sim:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop):
        self.rng = rng
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)
        self.mu = float(params['mu'])          # lognormal log-mean
        self.sigma = float(params['sigma'])    # lognormal log-std
        self.lam = float(params['lambda'][period])
        self.events = []
        self.n_balk = 0
        self.dep_sum = 0.0
        self.dep_count = 0
        self.s2_busy = 0.0

        fixed = fixed or {}
        self.fixed_service = fixed.get('service')
        self.svc_idx = 0

        ids = state.get('ids')
        q_ids = None
        s_ids = [None, None]
        if ids is None:
            q_ids = None
            s_ids = [-100, -101]
        else:
            q_ids = list(ids['queue'])
            s_ids = list(ids['servers'])

        # Waiting queue: deque of (customer id, arrival time)
        self.queue = deque()
        for i, a in enumerate(state['queue']):
            cid = q_ids[i] if q_ids is not None else -(i + 1)
            self.queue.append((cid, float(a)))

        # Servers: dict with id, arr, start, total, dep, or None if idle
        self.srv = [None, None]
        for k in (0, 1):
            s = state['servers'][k]
            if s is None:
                continue
            elapsed = float(s['elapsed'])
            total = s.get('total')
            if total is None:
                # Conditioned on exceeding elapsed: U ~ Uniform(F(e), 1), total = F^-1(U)
                F_e = self._cdf(elapsed)
                U = F_e + (1.0 - F_e) * float(self.rng.random())
                total = self._ppf(U)
            else:
                total = float(total)
            remaining = max(total - elapsed, 0.0)
            cid = s_ids[k]
            if cid is None and ids is None:
                cid = -100 if k == 0 else -101
            self.srv[k] = {
                'id': cid,
                'arr': float(s['arr']),
                'start': self.t_start - elapsed,
                'total': total,
                'dep': self.t_start + remaining,
            }

        # Arrivals in the window [t_start, t_stop): list of (time, customer id)
        if fixed.get('arrivals') is not None:
            arr = [(float(a), i) for i, a in enumerate(fixed['arrivals'])
                   if self.t_start <= float(a) < self.t_stop]
            arr.sort(key=lambda x: (x[0], x[1]))
        else:
            arr = []
            if self.lam > 0:
                t = self.t_start
                k = 0
                while True:
                    t += float(self.rng.exponential(1.0 / self.lam))
                    if t >= self.t_stop:
                        break
                    arr.append((t, k))
                    k += 1
        self.arrivals = arr
        self.ai = 0

    # ----- service -----
    def _cdf(self, x):
        if x <= 0:
            return 0.0
        return float(norm.cdf((math.log(x) - self.mu) / self.sigma))

    def _ppf(self, u):
        return float(math.exp(self.mu + self.sigma * norm.ppf(u)))

    def _next_service(self):
        if self.fixed_service is not None and self.svc_idx < len(self.fixed_service):
            v = float(self.fixed_service[self.svc_idx])
            self.svc_idx += 1
            return v
        z = float(self.rng.standard_normal())
        return float(math.exp(self.mu + self.sigma * z))  # S = exp(mu + sigma Z)

    def _start(self, k, cust, t):
        cid, arr = cust
        total = self._next_service()
        self.srv[k] = {'id': cid, 'arr': arr, 'start': t,
                       'total': total, 'dep': t + total}
        self.events.append((t, 'start', cid, k + 1))

    def _depart(self, k, t):
        s = self.srv[k]
        self.srv[k] = None
        self.dep_sum += t - s['arr']
        self.dep_count += 1
        if k == 1:
            self.s2_busy += t - max(s['start'], self.t_start)
        self.events.append((t, 'depart', s['id'], k + 1))

    # ----- start rules -----
    def _rule1(self, t):
        if self.srv[0] is None and self.queue:
            self._start(0, self.queue.popleft(), t)

    def _rule2(self, t):
        if self.srv[1] is None and len(self.queue) >= S2_THRESHOLD:
            self._start(1, self.queue.popleft(), t)

    # ----- main loop -----
    def _next_time(self):
        best = None
        for s in self.srv:
            if s is not None and (best is None or s['dep'] < best):
                best = s['dep']
        if self.ai < len(self.arrivals):
            ta = self.arrivals[self.ai][0]
            if best is None or ta < best:
                best = ta
        return best

    def _arrive(self, t):
        t_arr, cid = self.arrivals[self.ai]
        self.ai += 1
        in_system = len(self.queue) + sum(1 for s in self.srv if s is not None)
        if in_system >= CAPACITY:
            self.n_balk += 1
            self.events.append((t, 'balk', cid, None))
            return
        self.events.append((t, 'arrive', cid, None))
        self.queue.append((cid, t))
        self._rule1(t)
        self._rule2(t)

    def run(self):
        while True:
            t = self._next_time()
            if t is None or t >= self.t_stop:
                break
            # Departures at t first (Server 1 before Server 2), then arrivals.
            if self.srv[0] is not None and self.srv[0]['dep'] == t:
                self._depart(0, t)
                self._rule1(t)
                continue
            if self.srv[1] is not None and self.srv[1]['dep'] == t:
                self._depart(1, t)
                self._rule2(t)
                continue
            self._arrive(t)

        # Service still in progress at t_stop (Server 2 busy time to t_stop)
        if self.srv[1] is not None:
            self.s2_busy += self.t_stop - max(self.srv[1]['start'], self.t_start)

    def state_at_stop(self):
        queue = [a for (_, a) in self.queue]
        q_ids = [c for (c, _) in self.queue]
        servers = []
        s_ids = []
        for s in self.srv:
            if s is None:
                servers.append(None)
                s_ids.append(None)
            else:
                servers.append({'arr': s['arr'],
                                'elapsed': self.t_stop - s['start'],
                                'total': s['total']})
                s_ids.append(s['id'])
        return {'queue': queue, 'servers': servers,
                'ids': {'queue': q_ids, 'servers': s_ids}}


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    sim = _Sim(state, period, fixed, rng, params, t_start, t_stop)
    sim.run()

    y1 = sim.dep_sum / sim.dep_count if sim.dep_count > 0 else float('nan')
    window = sim.t_stop - sim.t_start
    y2 = sim.s2_busy / window if window > 0 else float('nan')

    out = {'y': (float(y1), float(y2)), 'n_balk': int(sim.n_balk)}
    if record:
        out['events'] = list(sim.events)
        out['state'] = sim.state_at_stop()
    return out
