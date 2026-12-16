"""Discrete-event simulator of the two-server help desk (System description, *Logic*).

simulate_period(state, period, fixed, rng, params=None, t_start, t_stop, record)
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8          # max customers in the system (queue + service)
S2_THRESHOLD = 3      # Server 2 starts only if at least this many are waiting (L4)
INF = math.inf

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), 'r', encoding='utf-8') as _fh:
    _DEFAULT_PARAMS = json.load(_fh)


def _draw_remaining_total(e, mu, sigma, rng):
    """Input model 3: total drawn from the lognormal given total > e.
    U uniform on (F(e), 1), total = F^-1(U)."""
    F = float(ndtr((math.log(e) - mu) / sigma)) if e > 0 else 0.0
    U = F + (1.0 - F) * rng.random()
    U = min(max(U, 1e-15), 1.0 - 1e-15)
    total = math.exp(mu + sigma * float(ndtri(U)))
    return max(total, e)


class _Sim:
    def __init__(self, t_start, t_stop, mu, sigma, rng, svc_list, record):
        self.t_start = t_start
        self.t_stop = t_stop
        self.mu = mu
        self.sigma = sigma
        self.rng = rng
        self.svc_list = svc_list
        self.svc_pos = 0
        self.record = record
        self.queue = deque()          # entries: (arr, id)
        self.srv = [None, None]       # entries: dict
        self.events = []
        self.sojourns = []
        self.busy2 = 0.0
        self.n_balk = 0

    # ---- helpers -------------------------------------------------------
    def rec(self, t, ev, cid, server):
        if self.record:
            self.events.append((float(t), ev, cid, server))

    def next_service(self):
        if self.svc_list is not None and self.svc_pos < len(self.svc_list):
            x = float(self.svc_list[self.svc_pos])
            self.svc_pos += 1
            return x
        return float(self.rng.lognormal(self.mu, self.sigma))

    def in_system(self):
        return len(self.queue) + (self.srv[0] is not None) + (self.srv[1] is not None)

    # ---- start rules ---------------------------------------------------
    def server1_rule(self, t):
        if self.srv[0] is None and len(self.queue) > 0:
            self._start(0, t)

    def server2_rule(self, t):
        if self.srv[1] is None and len(self.queue) >= S2_THRESHOLD:
            self._start(1, t)

    def _start(self, k, t):
        arr, cid = self.queue.popleft()
        x = self.next_service()
        self.srv[k] = {'arr': arr, 'id': cid, 'start': t, 'base_t': t,
                       'base_e': 0.0, 'total': x, 'dep': t + x}
        self.rec(t, 'start', cid, k + 1)

    # ---- event handlers --------------------------------------------------
    def depart(self, k, t):
        s = self.srv[k]
        self.srv[k] = None
        self.rec(t, 'depart', s['id'], k + 1)
        self.sojourns.append(t - s['arr'])
        if k == 1:
            self.busy2 += t - max(s['start'], self.t_start)
            self.server2_rule(t)
        else:
            self.server1_rule(t)

    def arrive(self, t, cid):
        if self.in_system() >= CAPACITY:
            self.rec(t, 'balk', cid, None)
            self.n_balk += 1
            return
        self.rec(t, 'arrive', cid, None)
        self.queue.append((t, cid))
        self.server1_rule(t)
        self.server2_rule(t)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['service_mu'])
    sigma = float(params['service_sigma'])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fixed_arr = fixed.get('arrivals')
    fixed_svc = fixed.get('service')
    svc_list = list(fixed_svc) if fixed_svc is not None else None

    sim = _Sim(t_start, t_stop, mu, sigma, rng, svc_list, record)

    # ---- customer ids of the input state ----------------------------------
    ids = state.get('ids') or {}
    queue_in = list(state.get('queue', []))
    q_ids = list(ids['queue']) if 'queue' in ids else [-(k + 1) for k in range(len(queue_in))]
    s_ids = list(ids['servers']) if 'servers' in ids else [-100, -101]
    for a, cid in zip(queue_in, q_ids):
        sim.queue.append((float(a), cid))

    # ---- customers in service at t_start -------------------------------
    servers_in = list(state.get('servers', [None, None]))
    for k in range(2):
        s = servers_in[k]
        if s is None:
            continue
        arr = float(s['arr'])
        e = float(s['elapsed'])
        tot = s.get('total')
        if tot is None:
            tot = _draw_remaining_total(e, mu, sigma, rng)     # input model 3
        else:
            tot = float(tot)
        rem = max(tot - e, 0.0)
        sim.srv[k] = {'arr': arr, 'id': s_ids[k], 'start': t_start - e,
                      'base_t': t_start, 'base_e': e,
                      'total': tot, 'dep': t_start + rem}

    # ---- arrivals in the window, in (time, id) order -----------------------
    if fixed_arr is not None:
        arr_list = [(float(t), cid) for cid, t in enumerate(fixed_arr)
                    if t_start <= float(t) < t_stop]
    else:
        arr_list = []
        lam = float(params['arrival_rate'][int(period)])
        if lam > 0:
            t = t_start
            cid = 0
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t_stop:
                    break
                arr_list.append((t, cid))
                cid += 1
    arr_list.sort(key=lambda x: (x[0], x[1]))

    result_empty = t_start >= t_stop
    if not result_empty:
        _run(sim, arr_list)
        # server 2 still busy at t_stop
        if sim.srv[1] is not None:
            s = sim.srv[1]
            sim.busy2 += t_stop - max(s['start'], t_start)

    y1 = float(np.mean(sim.sojourns)) if sim.sojourns else float('nan')
    span = t_stop - t_start
    y2 = sim.busy2 / span if span > 0 else float('nan')
    out = {'y': (y1, y2), 'n_balk': int(sim.n_balk)}

    if record:
        out['events'] = sim.events
        q_out = [a for a, _ in sim.queue]
        q_id_out = [cid for _, cid in sim.queue]
        srv_out = []
        srv_id_out = []
        for s in sim.srv:
            if s is None:
                srv_out.append(None)
                srv_id_out.append(None)
            else:
                srv_out.append({'arr': s['arr'],
                                'elapsed': s['base_e'] + (t_stop - s['base_t']),
                                'total': s['total']})
                srv_id_out.append(s['id'])
        out['state'] = {'queue': q_out, 'servers': srv_out,
                        'ids': {'queue': q_id_out, 'servers': srv_id_out}}
    return out


def _run(sim, arr_list):
    t_start, t_stop = sim.t_start, sim.t_stop
    i = 0
    n_arr = len(arr_list)
    checked = False      # start checks at t_start done

    while True:
        d1 = sim.srv[0]['dep'] if sim.srv[0] is not None else INF
        d2 = sim.srv[1]['dep'] if sim.srv[1] is not None else INF

        if not checked:
            # departures due at t_start are processed first (S1 then S2)
            if d1 <= t_start:
                sim.depart(0, t_start)
                continue
            if d2 <= t_start:
                sim.depart(1, t_start)
                continue
            # start of the simulated part: Server 1 rule, then Server 2 rule
            sim.server1_rule(t_start)
            sim.server2_rule(t_start)
            checked = True
            continue

        ta = arr_list[i][0] if i < n_arr else INF
        T = min(d1, d2, ta)
        if T >= t_stop:
            break
        if d1 == T:
            sim.depart(0, T)
        elif d2 == T:
            sim.depart(1, T)
        else:
            t, cid = arr_list[i]
            i += 1
            sim.arrive(t, cid)
