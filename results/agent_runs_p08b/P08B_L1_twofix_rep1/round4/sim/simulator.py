"""Discrete-event simulation of the call centre (3 agents, Premium and Standard callers).

Logic follows the System description exactly; see the comments for the rule each block implements.
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from surrogates import surrogate as sg  # loads sim/surrogates/surrogate.json once, at import

_TOL = 1e-6
_BALK_THRESHOLD = {'P': 8, 'S': 5}
_N_SERVERS = 3

with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _PARAMS = json.load(_f)


def _total_service(rng, mu, sigma, elapsed=0.0):
    """Draw a total service requirement T from the lognormal(mu, sigma).

    If elapsed > 0, T is drawn from the lognormal conditioned on T > elapsed:
    T = F^-1(F(e) + u (1 - F(e))), written with survival functions for stability
    (sf(Z) = sf(z_e) * (1 - u), with 1 - u uniform on (0, 1]).
    """
    if elapsed <= 0.0:
        return math.exp(mu + sigma * rng.standard_normal())
    z_e = (math.log(elapsed) - mu) / sigma
    sf_e = norm.sf(z_e)  # 1 - F(e)
    u = rng.random()
    z = norm.isf(sf_e * (1.0 - u))
    return math.exp(mu + sigma * z)


def _mean_or_nan(xs):
    return float(np.mean(xs)) if xs else float('nan')


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True."""
    p = _PARAMS if params is None else params
    mu = float(p['mu'])
    sigma = float(p['sigma'])
    lam = {'P': float(p['lambda_P'][period]), 'S': float(p['lambda_S'][period])}  # rate of the period simulated

    fixed = fixed or {}
    fixed_arrivals = fixed.get('arrivals')
    fixed_service = fixed.get('service')

    next_id = int(state['next_id'])
    queue = [dict(c) for c in state['queue']]

    # ---- Servers: busy[k] = {'c': caller, 'start': service start, 'total': T, 'depart': time}
    busy = [None] * _N_SERVERS
    for k in range(_N_SERVERS):
        c = state['servers'][k]
        if c is None:
            continue
        elapsed = float(c['elapsed'])
        svc_start = t_start - elapsed
        if c.get('total') is not None:
            total = float(c['total'])
        else:
            total = _total_service(rng, mu, sigma, elapsed)
        depart = max(svc_start + total, t_start)  # a remaining service of 0 ends at t_start
        busy[k] = {
            'c': {'id': c['id'], 'arr': float(c['arr']), 'q': float(c['q']), 'cls': c['cls']},
            'start': svc_start,
            'total': total,
            'depart': depart,
        }

    # ---- Arrivals in the window
    if fixed_arrivals is not None:
        arrivals = []
        for a in fixed_arrivals:
            t = float(a['t'])
            if t >= t_start - _TOL and t < t_stop - _TOL:
                arrivals.append({'t': t, 'id': int(a['id']), 'cls': a['cls']})
        arrivals.sort(key=lambda a: (a['t'], a['id']))
    else:
        drawn = []
        for cls in ('P', 'S'):
            if lam[cls] <= 0.0:
                continue
            t = t_start
            while True:
                t += rng.exponential(1.0 / lam[cls])
                if t >= t_stop - _TOL:
                    break
                drawn.append((t, cls))
        drawn.sort(key=lambda x: (x[0], x[1]))
        arrivals = []
        for i, (t, cls) in enumerate(drawn):
            arrivals.append({'t': t, 'id': next_id + i + 1, 'cls': cls})

    # ---- Service requirements: given values per server, else drawn
    svc_given = {k: [float(v) for v in fixed_service.get(str(k + 1), [])] if fixed_service else []
                 for k in range(_N_SERVERS)}
    svc_ptr = [0] * _N_SERVERS
    svc_used = [[] for _ in range(_N_SERVERS)]

    def next_service(k):
        if svc_ptr[k] < len(svc_given[k]):
            v = svc_given[k][svc_ptr[k]]
            svc_ptr[k] += 1
        else:
            v = math.exp(mu + sigma * rng.standard_normal())
        svc_used[k].append(v)
        return v

    events = []
    waits = {'P': [], 'S': []}
    calls = {'P': 0, 'S': 0}
    balks = {'P': 0, 'S': 0}
    processed_arrivals = []
    day = sg.Day(state['today'])  # private copy of the day so far, updated at every event

    def start(k, caller, t):
        total = next_service(k)
        busy[k] = {'c': caller, 'start': t, 'total': total, 'depart': t + total}
        waits[caller['cls']].append(t - caller['arr'])
        day.start(t, k + 1, caller['id'], t - caller['q'])
        if record:
            events.append((t, 'start', caller['id'], k + 1))

    def dispatch(t):
        # One pass over agents 1, 2, 3 (0-based k here).
        for k in range(_N_SERVERS):
            if busy[k] is not None or not queue:
                continue
            # Which class the agent takes: the fitted surrogate rule (replaces the class part of the rule).
            servers_now = [None if busy[i] is None else busy[i]['c'] for i in range(_N_SERVERS)]
            cls = sg.which_class({'queue': queue}, servers_now, day, t, k + 1)
            if cls is None:
                continue
            # Within the class: the caller who has waited longest (earliest arrival; ties by lower id).
            waiting = [c for c in queue if c['cls'] == cls]
            chosen = min(waiting, key=lambda c: (c['arr'], c['id']))
            queue.remove(chosen)
            start(k, chosen, t)

    # ---- Dispatch once on the given state at t_start
    dispatch(t_start)

    # ---- Event loop: call ends first (by agent), then arrivals (by id); dispatch after each
    ai = 0
    while True:
        dep_k = None
        dep_t = float('inf')
        for k in range(_N_SERVERS):
            if busy[k] is not None and busy[k]['depart'] < dep_t - _TOL:
                dep_k, dep_t = k, busy[k]['depart']
        if dep_k is not None and dep_t >= t_stop - _TOL:
            dep_k = None

        arr_t = arrivals[ai]['t'] if ai < len(arrivals) else float('inf')

        if dep_k is not None and dep_t <= arr_t + _TOL:
            job = busy[dep_k]
            busy[dep_k] = None  # the call ends and the agent becomes free
            day.complete(dep_t, dep_k + 1, job['c']['id'], job['total'])
            if record:
                events.append((dep_t, 'depart', job['c']['id'], dep_k + 1))
            dispatch(dep_t)
        elif ai < len(arrivals) and arr_t < t_stop - _TOL:
            a = arrivals[ai]
            ai += 1
            t, cls = a['t'], a['cls']
            calls[cls] += 1
            processed_arrivals.append(a)
            if len(queue) >= _BALK_THRESHOLD[cls]:
                balks[cls] += 1
                day.arrive(t, a['id'], cls)
                day.abandon(t, a['id'], cls)
                if record:
                    events.append((t, 'balk', a['id'], None))
            else:
                queue.append({'id': a['id'], 'arr': t, 'q': t, 'cls': cls})
                day.arrive(t, a['id'], cls)
                if record:
                    events.append((t, 'arrive', a['id'], None))
            dispatch(t)
        else:
            break

    # ---- Outputs over [t_start, t_stop)
    y1 = _mean_or_nan(waits['P'])
    y2 = _mean_or_nan(waits['S'])
    y3 = balks['P'] / calls['P'] if calls['P'] > 0 else float('nan')
    y4 = balks['S'] / calls['S'] if calls['S'] > 0 else float('nan')
    out = {'y': (y1, y2, y3, y4)}

    if record:
        servers_out = []
        for k in range(_N_SERVERS):
            job = busy[k]
            if job is None:
                servers_out.append(None)
            else:
                c = job['c']
                servers_out.append({
                    'id': c['id'], 'arr': c['arr'], 'q': c['q'], 'cls': c['cls'],
                    'elapsed': t_stop - job['start'],
                    'total': job['total'],
                })
        next_id_out = max([next_id] + [a['id'] for a in processed_arrivals])
        out['events'] = events
        out['state'] = {
            'next_id': next_id_out,
            'queue': [dict(c) for c in queue],
            'servers': servers_out,
        }
        out['inputs'] = {
            'arrivals': [{'t': a['t'], 'id': a['id'], 'cls': a['cls']} for a in processed_arrivals],
            'service': {str(k + 1): list(svc_used[k]) for k in range(_N_SERVERS)},
        }
    return out
