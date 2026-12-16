"""Discrete-event simulator of the two-class call centre (see CLAUDE.md, System description).

Entry point: simulate_period(state, period, fixed, rng, params=None, t_start, t_stop, record).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_MINUTES = 30.0
N_AGENTS = 3
WAIT_LIMIT = 5.0  # minutes; rule 1 of the dispatch rule

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')

# Loaded once at import, as required by the interface.
try:
    with open(_PARAMS_PATH, 'r', encoding='utf-8') as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:
    _DEFAULT_PARAMS = None


def _resolve_params(params):
    p = params if params is not None else _DEFAULT_PARAMS
    if p is None:
        raise RuntimeError('no parameters: run sim/fit.py to create sim/params.json')
    return p


def _remaining_total_given_elapsed(e, mu, sigma, rng):
    """Full requirement X ~ lognormal(mu, sigma) conditioned on X > e, drawn by inversion.

    u ~ Uniform(F(e), 1), X = F^-1(u). Returns X (the full requirement).
    """
    if e > 0.0:
        Fe = float(ndtr((math.log(e) - mu) / sigma))
    else:
        Fe = 0.0
    u = float(rng.uniform(Fe, 1.0))
    if u >= 1.0:
        u = float(np.nextafter(1.0, 0.0))
    x = math.exp(mu + sigma * float(ndtri(u))) if u > 0.0 else 0.0
    return max(x, e)


class _Sim:
    def __init__(self, mu, sigma, rng, fixed_service, record):
        self.mu = mu
        self.sigma = sigma
        self.rng = rng
        self.fixed_service = fixed_service
        self.svc_ptr = 0
        self.record = record
        self.events = []
        self.waits = {'P': [], 'S': []}
        self.queue = []          # waiting customers, earliest arrival first
        self.agents = [None] * N_AGENTS

    # ---- service requirement -------------------------------------------
    def _next_service(self):
        if self.svc_ptr < len(self.fixed_service):
            v = float(self.fixed_service[self.svc_ptr])
            self.svc_ptr += 1
            return v
        return math.exp(self.mu + self.sigma * float(self.rng.standard_normal()))

    # ---- logic ----------------------------------------------------------
    def _start(self, cust, a, t):
        s = self._next_service()
        self.agents[a] = {'id': cust['id'], 'cls': cust['cls'], 'arr': cust['arr'],
                          'start': t, 'dep': t + s, 'total': s}
        self.waits[cust['cls']].append(t - cust['arr'])
        if self.record:
            self.events.append((t, 'start', cust['id'], a + 1, cust['cls']))

    def _pick(self, t):
        """Dispatch rule. Returns the index in the queue of the customer to serve."""
        s_idx = None
        n_s = 0
        for i, c in enumerate(self.queue):
            if c['cls'] == 'S':
                n_s += 1
                if s_idx is None:
                    s_idx = i
        p_idx = None
        for i, c in enumerate(self.queue):
            if c['cls'] == 'P':
                p_idx = i
                break
        # 1. S* waited at least 5 - 0.5 * n_S minutes (n_S = Standard customers in queue, incl. S*)
        if s_idx is not None and t - self.queue[s_idx]['arr'] >= WAIT_LIMIT - 0.5 * n_s:
            return s_idx
        # 2. otherwise P*
        if p_idx is not None:
            return p_idx
        # 3. otherwise S*
        return s_idx

    def process_departures(self, t):
        """Departures due at t, in agent-number order; a freed agent takes from the queue."""
        while True:
            found = False
            for a in range(N_AGENTS):
                ag = self.agents[a]
                if ag is not None and ag['dep'] == t:
                    found = True
                    if self.record:
                        self.events.append((t, 'depart', ag['id'], a + 1, ag['cls']))
                    self.agents[a] = None
                    if self.queue:
                        c = self.queue.pop(self._pick(t))
                        self._start(c, a, t)
            if not found:
                break

    def process_arrival(self, cust, t):
        if self.record:
            self.events.append((t, 'arrive', cust['id'], None, cust['cls']))
        for a in range(N_AGENTS):
            if self.agents[a] is None:
                self._start(cust, a, t)
                return
        self.queue.append(cust)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False):
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2)}, plus 'events' and 'state' when record=True.
    """
    p = _resolve_params(params)
    if not 0 <= int(period) < 16:
        raise ValueError('period must be 0..15')
    mu = float(p['service']['mu'])
    sigma = float(p['service']['sigma'])
    lam = {'P': float(p['arrival_rate']['P'][period]),
           'S': float(p['arrival_rate']['S'][period])}

    fixed = fixed or {}
    fixed_arr = {'P': fixed.get('arrivals_premium'), 'S': fixed.get('arrivals_standard')}
    fixed_service = list(fixed.get('service') or [])
    t_start = float(t_start)
    t_stop = float(t_stop)

    sim = _Sim(mu, sigma, rng, fixed_service, record)
    both_fixed = fixed_arr['P'] is not None and fixed_arr['S'] is not None

    # ---- arrivals -------------------------------------------------------
    items = []  # (time, rank, cls); rank 0 = Premium, so Premium first at ties
    for X in ('P', 'S'):
        rank = 0 if X == 'P' else 1
        if fixed_arr[X] is not None:
            for a in fixed_arr[X]:
                items.append((float(a), rank, X))
        else:
            L = min(t_stop, PERIOD_MINUTES) - t_start
            if L > 0.0 and lam[X] > 0.0:
                n = int(rng.poisson(lam[X] * L))
                for a in t_start + rng.uniform(0.0, L, size=n):
                    items.append((float(a), rank, X))
    items.sort(key=lambda x: (x[0], x[1]))

    arr_list = []
    counter = 0
    for idx, (t, _, X) in enumerate(items):
        if not (t_start <= t < t_stop):
            continue
        cid = idx if both_fixed else counter
        counter += 1
        arr_list.append({'t': t, 'cls': X, 'id': cid})

    # ---- initial state ----------------------------------------------------
    ids = state.get('ids') or {}
    q_ids = ids.get('queue')
    s_ids = ids.get('servers')
    for i, c in enumerate(state['queue']):
        cid = q_ids[i] if q_ids is not None else -(i + 1)
        sim.queue.append({'id': cid, 'cls': c['cls'], 'arr': float(c['arr'])})

    # Remaining service of customers in service (drawn after arrivals, agent order).
    for a in range(N_AGENTS):
        s = state['servers'][a]
        if s is None:
            continue
        cid = s_ids[a] if s_ids is not None else -100 - a
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            total = _remaining_total_given_elapsed(e, mu, sigma, rng)
        total = max(float(total), e)
        dep = t_start + (total - e)
        sim.agents[a] = {'id': cid, 'cls': s['cls'], 'arr': float(s['arr']),
                         'start': t_start - e, 'dep': dep, 'total': total}

    # ---- event loop -----------------------------------------------------
    ai = 0
    while True:
        deps = [ag['dep'] for ag in sim.agents if ag is not None]
        cands = []
        if deps:
            cands.append(min(deps))
        if ai < len(arr_list):
            cands.append(arr_list[ai]['t'])
        if not cands:
            break
        t = min(cands)
        if t >= t_stop:
            break
        sim.process_departures(t)
        while ai < len(arr_list) and arr_list[ai]['t'] == t:
            cust = arr_list[ai]
            ai += 1
            sim.process_arrival({'id': cust['id'], 'cls': cust['cls'], 'arr': t}, t)
            sim.process_departures(t)  # only matters for zero service times

    # ---- outputs ----------------------------------------------------------
    def _mean(xs):
        return float(np.mean(xs)) if xs else float('nan')

    out = {'y': (_mean(sim.waits['P']), _mean(sim.waits['S']))}

    if record:
        out['events'] = sim.events
        q_state = [{'arr': c['arr'], 'cls': c['cls']} for c in sim.queue]
        servers = []
        srv_ids = []
        for ag in sim.agents:
            if ag is None:
                servers.append(None)
                srv_ids.append(None)
            else:
                servers.append({'arr': ag['arr'], 'cls': ag['cls'],
                                'elapsed': t_stop - ag['start'], 'total': ag['total']})
                srv_ids.append(ag['id'])
        out['state'] = {
            'queue': q_state,
            'servers': servers,
            'ids': {'queue': [c['id'] for c in sim.queue], 'servers': srv_ids},
        }
    return out
