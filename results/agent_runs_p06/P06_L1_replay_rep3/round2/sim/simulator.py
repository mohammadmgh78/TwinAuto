"""Discrete-event simulator of the three-agent call centre (Premium / Standard).

Implements the *Logic* and *Interface* sections of the System description in
CLAUDE.md. Parameters come from fit() (sim/params.json by default).
"""
import collections
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
with open(_PARAMS_PATH, 'r', encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

PERIOD_LEN = 30.0
SWITCH_BASE = 5.0      # minutes: rule 1 threshold is 5 - 0.5 * n_S
SWITCH_PER_S = 0.5
N_AGENTS = 3
_INF = float('inf')


def _poisson_times(rng, rate, t0, t1):
    """Arrival times of a Poisson process of the given rate in [t0, t1)."""
    times = []
    if rate <= 0:
        return times
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        times.append(t)
    return times


class _Sim:
    def __init__(self, params, fixed_service, rng, t_start, t_stop, record):
        self.mu = float(params['mu'])
        self.sigma = float(params['sigma'])
        self.rng = rng
        self.t_start = t_start
        self.t_stop = t_stop
        self.record = record
        self.fixed_service = fixed_service   # list or None
        self.svc_idx = 0
        self.qP = collections.deque()        # waiting Premium, arrival order
        self.qS = collections.deque()        # waiting Standard, arrival order
        self.servers = [None] * N_AGENTS     # per agent: dict or None
        self.waits = {'P': [], 'S': []}
        self.events = []
        self.seq = 0

    # ----- service requirements -------------------------------------------
    def _draw_service(self):
        if self.fixed_service is not None and self.svc_idx < len(self.fixed_service):
            x = float(self.fixed_service[self.svc_idx])
            self.svc_idx += 1
            return x
        return math.exp(self.mu + self.sigma * self.rng.standard_normal())

    def _enqueue(self, cust_id, arr, cls):
        entry = {'id': cust_id, 'arr': arr, 'cls': cls, 'seq': self.seq}
        self.seq += 1
        (self.qP if cls == 'P' else self.qS).append(entry)

    # ----- dispatch ---------------------------------------------------------
    def dispatch(self, t):
        """Apply dispatch at instant t."""
        while True:
            idle = [k for k in range(N_AGENTS) if self.servers[k] is None]
            if not idle or (not self.qP and not self.qS):
                return
            k = idle[0]
            sh = self.qS[0] if self.qS else None     # earliest waiting Standard
            ph = self.qP[0] if self.qP else None     # earliest waiting Premium
            n_s = len(self.qS)                        # Standard customers waiting, incl. SH
            threshold = SWITCH_BASE - SWITCH_PER_S * n_s
            if sh is not None and (t - sh['arr']) >= threshold:
                cust = self.qS.popleft()             # rule 1
            elif ph is not None:
                cust = self.qP.popleft()             # rule 2
            else:
                cust = self.qS.popleft()             # rule 3 (queue non-empty, so SH exists)
            x = self._draw_service()
            self.servers[k] = {'id': cust['id'], 'arr': cust['arr'], 'cls': cust['cls'],
                               'start': t, 'total': x, 'depart': t + x}
            if self.t_start <= t < self.t_stop:
                self.waits[cust['cls']].append(t - cust['arr'])
                if self.record:
                    self.events.append((t, 'start', cust['id'], k + 1, cust['cls']))

    # ----- main loop --------------------------------------------------------
    def run(self, queue_init, servers_init, ids_init, arrivals):
        # Initial state: queue in arrival order.
        for i, c in enumerate(queue_init):
            cid = ids_init['queue'][i]
            self._enqueue(cid, float(c['arr']), c['cls'])

        # Customers already in service at t_start.
        for k in range(N_AGENTS):
            s = servers_init[k]
            if s is None:
                self.servers[k] = None
                continue
            cid = ids_init['servers'][k]
            e = float(s['elapsed'])
            start_virtual = self.t_start - e   # so that elapsed = t - start_virtual
            if s.get('total') is not None:
                x = float(s['total'])
            else:
                # X > e; draw X from the lognormal conditioned on X > e.
                f_e = float(ndtr((math.log(e) - self.mu) / self.sigma)) if e > 0 else 0.0
                u_hi = 1.0 - 1e-16
                u = self.rng.uniform(f_e, u_hi) if f_e < u_hi else u_hi
                x = math.exp(self.mu + self.sigma * float(ndtri(u)))
            depart = max(start_virtual + x, self.t_start)
            self.servers[k] = {'id': cid, 'arr': float(s['arr']), 'cls': s['cls'],
                               'start': start_virtual, 'total': x, 'depart': depart}

        # Before the first event: one dispatch pass.
        self.dispatch(self.t_start)

        arr_idx = 0
        n_arr = len(arrivals)
        while True:
            td = min((s['depart'] for s in self.servers if s is not None), default=_INF)
            ta = arrivals[arr_idx][0] if arr_idx < n_arr else _INF
            tn = min(td, ta)
            if tn == _INF or tn >= self.t_stop:
                break
            t = tn

            # Step 1: departures at t, in increasing agent number, dispatch after each.
            while True:
                due = [k for k in range(N_AGENTS)
                       if self.servers[k] is not None and self.servers[k]['depart'] <= t]
                if not due:
                    break
                k = due[0]
                s = self.servers[k]
                self.servers[k] = None
                if self.record:
                    self.events.append((t, 'depart', s['id'], k + 1, s['cls']))
                self.dispatch(t)

            # Step 2: arrivals at t (Premium before Standard), dispatch after each.
            while arr_idx < n_arr and arrivals[arr_idx][0] <= t:
                _, cls, cid = arrivals[arr_idx]
                arr_idx += 1
                if self.record:
                    self.events.append((t, 'arrive', cid, None, cls))
                self._enqueue(cid, t, cls)
                self.dispatch(t)

    # ----- outputs ----------------------------------------------------------
    def outputs(self):
        y1 = float(np.mean(self.waits['P'])) if self.waits['P'] else float('nan')
        y2 = float(np.mean(self.waits['S'])) if self.waits['S'] else float('nan')
        return y1, y2

    def end_state(self):
        t_stop = self.t_stop
        waiting = sorted(list(self.qP) + list(self.qS), key=lambda c: c['seq'])
        queue = [{'arr': c['arr'], 'cls': c['cls']} for c in waiting]
        q_ids = [c['id'] for c in waiting]
        servers = []
        s_ids = []
        for s in self.servers:
            if s is None:
                servers.append(None)
                s_ids.append(None)
            else:
                servers.append({'arr': s['arr'], 'cls': s['cls'],
                                'elapsed': t_stop - s['start'], 'total': s['total']})
                s_ids.append(s['id'])
        return {'queue': queue, 'servers': servers, 'ids': {'queue': q_ids, 'servers': s_ids}}


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    if not 0 <= int(period) < len(params['lambda_P']):
        raise ValueError('period out of range')
    fixed = fixed or {}
    fx_p = fixed.get('arrivals_premium')
    fx_s = fixed.get('arrivals_standard')
    fx_svc = fixed.get('service')
    if fx_svc is not None:
        fx_svc = [float(x) for x in fx_svc]

    # ----- arrivals: (time, cls) sorted by time, Premium first on ties -------
    both_fixed = fx_p is not None and fx_s is not None
    raw = []
    for cls, fx in (('P', fx_p), ('S', fx_s)):
        if fx is not None:
            times = [float(t) for t in fx]
        else:
            lam = float(params['lambda_P' if cls == 'P' else 'lambda_S'][int(period)])
            times = _poisson_times(rng, lam, t_start, PERIOD_LEN)
        raw.extend((t, cls) for t in times)
    raw.sort(key=lambda a: (a[0], 0 if a[1] == 'P' else 1))

    # Customer ids: position in the whole period if both lists are fixed;
    # otherwise numbered 0, 1, 2, ... from t_start in order of time.
    arrivals = []
    if both_fixed:
        for i, (t, cls) in enumerate(raw):
            if t >= t_start:
                arrivals.append((t, cls, i))
    else:
        k = 0
        for t, cls in raw:
            if t >= t_start:
                arrivals.append((t, cls, k))
                k += 1

    # ----- initial state and ids ---------------------------------------------
    queue_init = state.get('queue', [])
    servers_init = state['servers']
    ids = state.get('ids')
    if ids is None:
        ids = {'queue': [-(i + 1) for i in range(len(queue_init))],
               'servers': [-100 - k for k in range(N_AGENTS)]}
    else:
        ids = {'queue': list(ids['queue']),
               'servers': list(ids['servers'])}

    sim = _Sim(params, fx_svc, rng, float(t_start), float(t_stop), record)
    sim.run(queue_init, servers_init, ids, arrivals)

    y1, y2 = sim.outputs()
    result = {'y': (y1, y2)}
    if record:
        result['events'] = sim.events
        result['state'] = sim.end_state()
    return result
