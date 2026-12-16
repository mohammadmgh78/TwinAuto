"""Discrete-event simulator of the help desk.

Two servers (Server 1, Server 2), one FCFS queue, at most 6 customers in the system.
Logic and input models follow the System description in CLAUDE.md.
"""
import json
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')

with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

CAPACITY = 6              # max customers in the system
RULE2_THRESHOLD = 5       # Server 2 overflow: waiting customers needed
_EVENT_ARRIVE_PRIO = 2    # completions (prio 0 = S1, 1 = S2) come before arrivals


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    t_start = float(t_start)
    t_stop = float(t_stop)
    lam = float(params['arrival_rate'][int(period)])
    mu = float(params['service_rate'])

    fixed_arr = fixed.get('arrivals') if fixed else None
    fixed_svc = fixed.get('service') if fixed else None

    events = []
    n_balk = 0
    dep_sum = 0.0
    dep_count = 0
    busy2 = 0.0                       # Server 2 busy time inside [t_start, t_stop)
    svc_idx = 0                       # next unused fixed service requirement

    # ---- ids -------------------------------------------------------------
    ids = state.get('ids')
    if ids is None:
        queue_ids_in = [-(i + 1) for i in range(len(state['queue']))]
        server_ids_in = [-100, -101]
    else:
        queue_ids_in = list(ids['queue'])
        server_ids_in = list(ids['servers'])

    def _record(t, ev, cust, server):
        if record:
            events.append((float(t), ev, cust, server))

    def draw_service():
        nonlocal svc_idx
        if fixed_svc is not None and svc_idx < len(fixed_svc):
            v = float(fixed_svc[svc_idx])
            svc_idx += 1
            return v
        return float(rng.exponential(1.0 / mu))

    # ---- initial system state ------------------------------------------
    queue = []   # list of dicts {'id', 'arr'}, front first
    for q_arr, q_id in zip(state['queue'], queue_ids_in):
        queue.append({'id': q_id, 'arr': float(q_arr)})

    # servers[0] = Server 1, servers[1] = Server 2.
    # Entry: {'id','arr','begin','e0','total','end'}; elapsed(t) = e0 + (t - begin),
    # service ends at 'end' = begin + (total - e0).
    servers = [None, None]
    for s in (0, 1):
        srv = state['servers'][s]
        if srv is None:
            continue
        e0 = float(srv['elapsed'])
        if srv.get('total') is None:
            remaining = float(rng.exponential(1.0 / mu))
            total = e0 + remaining
        else:
            total = float(srv['total'])
            remaining = total - e0
        if remaining < -1e-9:
            raise ValueError('elapsed service exceeds total requirement')
        remaining = max(remaining, 0.0)
        servers[s] = {
            'id': server_ids_in[s],
            'arr': float(srv['arr']),
            'begin': t_start,
            'e0': e0,
            'total': total,
            'end': t_start + remaining,
        }
        if s == 1 and t_start < t_stop:
            busy2 += max(0.0, min(t_start + remaining, t_stop) - t_start)

    # ---- arrivals --------------------------------------------------------
    if fixed_arr is not None:
        arr_times = [float(t) for t in fixed_arr]
        arr_order = sorted(
            (k for k in range(len(arr_times)) if arr_times[k] >= t_start),
            key=lambda k: (arr_times[k], k))
        arr_pos = 0

        def next_arrival():
            """Return (time, id) of the next arrival, or None."""
            if arr_pos < len(arr_order):
                k = arr_order[arr_pos]
                return (arr_times[k], k)
            return None

        def advance_arrival():
            nonlocal arr_pos
            arr_pos += 1
    else:
        sim_state = {'next_t': None, 'next_id': 0}
        if lam > 0:
            sim_state['next_t'] = t_start + float(rng.exponential(1.0 / lam))
        sim_state['next_id'] = 0

        def next_arrival():
            if sim_state['next_t'] is None:
                return None
            return (sim_state['next_t'], sim_state['next_id'])

        def advance_arrival():
            sim_state['next_t'] = sim_state['next_t'] + float(rng.exponential(1.0 / lam))
            sim_state['next_id'] += 1

    # ---- start rules -----------------------------------------------------
    def start_service(s, t):
        nonlocal busy2
        cust = queue.pop(0)
        total = draw_service()
        end = t + total
        servers[s] = {'id': cust['id'], 'arr': cust['arr'], 'begin': t,
                      'e0': 0.0, 'total': total, 'end': end}
        _record(t, 'start', cust['id'], s + 1)
        if s == 1:
            busy2 += max(0.0, min(end, t_stop) - t)

    def rule1(t):
        # Rule 1 (Server 1): idle and at least one waiting -> start the front customer.
        if servers[0] is None and len(queue) >= 1:
            start_service(0, t)

    def rule2(t):
        # Rule 2 (Server 2, overflow): idle and at least 5 waiting -> start the front customer.
        if servers[1] is None and len(queue) >= RULE2_THRESHOLD:
            start_service(1, t)

    # Checks on the given state, before any event at t_start.
    if t_start < t_stop:
        rule1(t_start)
        rule2(t_start)

    # ---- event loop ------------------------------------------------------
    while True:
        cands = []
        for s in (0, 1):
            if servers[s] is not None and servers[s]['end'] < t_stop:
                cands.append((servers[s]['end'], s))           # prio s: 0 = S1, 1 = S2
        a = next_arrival()
        if a is not None and a[0] < t_stop:
            cands.append((a[0], _EVENT_ARRIVE_PRIO))
        if not cands:
            break

        t, prio = min(cands)
        if prio < _EVENT_ARRIVE_PRIO:
            # service completion
            s = prio
            e = servers[s]
            servers[s] = None
            _record(t, 'depart', e['id'], s + 1)
            dep_sum += t - e['arr']
            dep_count += 1
            if s == 0:
                rule1(t)
            else:
                rule2(t)
        else:
            # arrival
            _, k = a
            advance_arrival()
            in_system = len(queue) + sum(1 for x in servers if x is not None)
            if in_system >= CAPACITY:
                _record(t, 'balk', k, None)
                n_balk += 1
            else:
                queue.append({'id': k, 'arr': t})
                _record(t, 'arrive', k, None)
                rule1(t)
                rule2(t)

    # ---- outputs ---------------------------------------------------------
    y1 = dep_sum / dep_count if dep_count > 0 else float('nan')
    width = t_stop - t_start
    y2 = busy2 / width if width > 0 else float('nan')
    result = {'y': (y1, y2), 'n_balk': n_balk}

    if record:
        out_servers = []
        out_server_ids = []
        for s in (0, 1):
            e = servers[s]
            if e is None:
                out_servers.append(None)
                out_server_ids.append(None)
            else:
                out_servers.append({
                    'arr': e['arr'],
                    'elapsed': e['e0'] + (t_stop - e['begin']),
                    'total': e['total'],
                })
                out_server_ids.append(e['id'])
        result['events'] = events
        result['state'] = {
            'queue': [q['arr'] for q in queue],
            'servers': out_servers,
            'ids': {'queue': [q['id'] for q in queue], 'servers': out_server_ids},
        }
    return result
