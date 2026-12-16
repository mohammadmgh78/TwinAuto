"""Discrete-event simulator of the help desk (see CLAUDE.md, System description).

Logic constants from the System description:
  - capacity 8 customers in the system (queued + in service); arrivals at 8 balk;
  - Server 1 starts the queue head whenever idle and queue not empty;
  - Server 2 starts the queue head only if idle, checked (on its own completion, on a join
    while idle, or at t_start if idle) and at least 3 customers are waiting at that moment;
  - processing order per instant: departures, starts, then arrivals (each followed by starts).
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
OVERFLOW_THRESHOLD = 3
PERIOD_MINUTES = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load_default_params():
    with open(os.path.join(_HERE, 'params.json'), 'r', encoding='utf-8') as f:
        return json.load(f)


_DEFAULT_PARAMS = _load_default_params()


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p['mu'])
    sigma = float(p['sigma'])
    lam = float(p['arrival_rate'][int(period)])

    t_start = float(t_start)
    t_stop = float(t_stop)
    if fixed is None:
        fixed = {'arrivals': None, 'service': None}
    fixed_arr = fixed.get('arrivals')
    fixed_svc = fixed.get('service')

    # ---- helpers -------------------------------------------------------------------------
    svc_list = [float(x) for x in fixed_svc] if fixed_svc is not None else []
    svc_pos = 0

    def draw_service():
        """Service requirement for a customer starting service at or after t_start."""
        nonlocal svc_pos
        if svc_pos < len(svc_list):
            s = svc_list[svc_pos]
            svc_pos += 1
            return s
        return math.exp(mu + sigma * rng.standard_normal())

    def draw_total_given_elapsed(e):
        """Total requirement of a customer in service at t_start, given elapsed time e,
        drawn from the lognormal conditioned on S > e (inverse-CDF method)."""
        fe = float(ndtr((math.log(e) - mu) / sigma)) if e > 0 else 0.0
        u = fe + (1.0 - fe) * rng.random()
        u = min(max(u, 1e-300), 1.0 - 1e-16)
        return math.exp(mu + sigma * float(ndtri(u)))

    # ---- initial state -------------------------------------------------------------------
    state_queue = list(state.get('queue') or [])
    state_servers = list(state['servers'])
    ids = state.get('ids')
    if ids is None:
        q_ids = [-(i + 1) for i in range(len(state_queue))]
        srv_ids = [-100, -101]
    else:
        q_ids = list(ids['queue'])
        srv_ids = list(ids['servers'])
        # Busy servers without a given id fall back to the events.csv convention.
        for k, default in ((0, -100), (1, -101)):
            if srv_ids[k] is None:
                srv_ids[k] = default

    queue = deque({'id': q_ids[i], 'arr': float(a)} for i, a in enumerate(state_queue))

    # servers[k]: dict with id, arr, total, e0 (elapsed at t_begin), t_begin, start, end; or None
    servers = [None, None]
    for k in range(2):
        s = state_servers[k]
        if s is None:
            continue
        arr = float(s['arr'])
        e = float(s['elapsed'])
        tot = s.get('total')
        if tot is None:
            tot = draw_total_given_elapsed(e)
        else:
            tot = float(tot)
        remaining = max(0.0, tot - e)   # total - elapsed >= 0 by construction; guard rounding
        servers[k] = {
            'id': srv_ids[k], 'arr': arr, 'total': tot,
            'e0': e, 't_begin': t_start, 'start': t_start, 'end': t_start + remaining,
        }

    # ---- arrivals ------------------------------------------------------------------------
    if fixed_arr is not None:
        arr_list = [(float(t), i) for i, t in enumerate(fixed_arr) if float(t) >= t_start]
        arr_list.sort(key=lambda x: (x[0], x[1]))
    else:
        arr_list = []
        if lam > 0:
            t = t_start
            i = 0
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= PERIOD_MINUTES:
                    break
                arr_list.append((t, i))
                i += 1
    ia = 0

    # ---- simulation ----------------------------------------------------------------------
    events = [] if record else None

    def rec(t, ev, cid, srv):
        if record:
            events.append((float(t), ev, cid, srv))

    def start_service(k, t, cust):
        S = draw_service()
        servers[k] = {
            'id': cust['id'], 'arr': cust['arr'], 'total': S,
            'e0': 0.0, 't_begin': t, 'start': t, 'end': t + S,
        }
        rec(t, 'start', cust['id'], k + 1)

    def step2(t, check_s2):
        """Starts: Server 1 if idle and queue non-empty; then the Server 2 check if idle and checked."""
        if servers[0] is None and queue:
            start_service(0, t, queue.popleft())
        if check_s2 and servers[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
            start_service(1, t, queue.popleft())

    y1_sum = 0.0
    y1_n = 0
    busy2 = 0.0
    n_balk = 0

    first = True
    while True:
        if first:
            t = t_start
        else:
            next_dep = min((sv['end'] for sv in servers if sv is not None), default=math.inf)
            next_arr = arr_list[ia][0] if ia < len(arr_list) else math.inf
            t = min(next_dep, next_arr)
        if t == math.inf or t >= t_stop:
            break

        # Server 2 is checked at t by rule 1 (completion) or rule 3 (t_start, if idle).
        check_s2 = first
        first = False

        # 1. Departures: Server 1 first, then Server 2.
        for k in (0, 1):
            sv = servers[k]
            if sv is not None and sv['end'] == t:
                rec(t, 'depart', sv['id'], k + 1)
                y1_sum += t - sv['arr']
                y1_n += 1
                if k == 1:
                    busy2 += t - max(sv['start'], t_start)
                    check_s2 = True
                servers[k] = None

        # 2. Starts.
        step2(t, check_s2)

        # 3. Arrivals at t, in order.
        while ia < len(arr_list) and arr_list[ia][0] == t:
            at, cid = arr_list[ia]
            ia += 1
            in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if in_system >= CAPACITY:
                rec(t, 'balk', cid, None)
                n_balk += 1
            else:
                rec(t, 'arrive', cid, None)
                queue.append({'id': cid, 'arr': at})
                step2(t, True)   # join: Server 1 if idle, then Server 2 check (rule 2)

    # Server 2 still busy at t_stop: count its busy time up to t_stop.
    if servers[1] is not None:
        busy2 += t_stop - max(servers[1]['start'], t_start)

    window = t_stop - t_start
    y1 = (y1_sum / y1_n) if y1_n > 0 else float('nan')
    y2 = (busy2 / window) if window > 0 else float('nan')

    out = {'y': (float(y1), float(y2)), 'n_balk': int(n_balk)}

    if record:
        end_servers = []
        for sv in servers:
            if sv is None:
                end_servers.append(None)
            else:
                elapsed = sv['e0'] + (t_stop - sv['t_begin'])
                end_servers.append({'arr': sv['arr'], 'elapsed': float(elapsed),
                                    'total': float(sv['total'])})
        out['events'] = events
        out['state'] = {
            'queue': [q['arr'] for q in queue],
            'servers': end_servers,
            'ids': {
                'queue': [q['id'] for q in queue],
                'servers': [sv['id'] if sv is not None else None for sv in servers],
            },
        }
    return out
