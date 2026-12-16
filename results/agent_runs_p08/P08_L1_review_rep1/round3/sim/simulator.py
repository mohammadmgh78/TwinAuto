"""Discrete-event simulator of the call centre (CLAUDE.md, System description).

Logic implemented exactly as stated:
  * 3 agents, one unlimited FIFO queue, Premium (P) and Standard (S) customers.
  * Start at call: lowest-numbered free agent, else join the queue.
  * Agent becomes free: let S* be the longest-waiting Standard customer.
    (1) If S* waited >= 2 min: take S* if no Premium waits; if a Premium waits,
        take S* with probability p, else the longest-waiting Premium.
    (2) Else: longest-waiting Premium if any, else S*.
  * Instant t: (1) completions in agent order 1,2,3 (each frees agent and applies
    the rule), (2) hang-ups of waiting customers whose patience ends at t,
    (3) calls, Premium before Standard.
"""
import json
import math
import os

import numpy as np
from scipy.stats import truncnorm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _PARAMS = json.load(_f)

_NAN = float('nan')
_INF = float('inf')
_TYPE_ORDER = {'P': 0, 'S': 1}
_STD_PRIORITY_WAIT = 2.0


def _weibull_cond(rng, shape, scale, w=0.0):
    """Draw a Weibull(shape, scale) patience conditional on exceeding w.

    S(p) = exp(-(p/scale)^shape); P(X > p | X > w) = S(p)/S(w).
    Inverse transform: p = scale * ((w/scale)^shape - ln u)^(1/shape).
    """
    u = 1.0 - rng.random()  # in (0, 1]
    return scale * ((w / scale) ** shape - math.log(u)) ** (1.0 / shape)


def _lognormal_cond(rng, mu, sigma, e=0.0):
    """Draw a lognormal(mu, sigma) service total conditional on exceeding e."""
    if e <= 0.0:
        z = rng.standard_normal()
    else:
        a = (math.log(e) - mu) / sigma
        z = float(truncnorm.rvs(a, np.inf, random_state=rng))
    return math.exp(mu + sigma * z)


def _remove(lst, obj):
    """Remove obj from lst by identity."""
    for i, x in enumerate(lst):
        if x is obj:
            del lst[i]
            return


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
    prm = _PARAMS if params is None else params
    fixed = fixed or {}
    t_start = float(t_start)
    t_stop = float(t_stop)

    pat_par = {X: (float(prm['patience'][X]['shape']), float(prm['patience'][X]['scale']))
               for X in ('P', 'S')}
    mu = float(prm['service']['mu'])
    sigma = float(prm['service']['sigma'])
    rates = prm['arrival_rate']
    p_std = float(prm['standard_choice_prob'])

    today = state.get('today') or {}
    arr_fixed = {'P': fixed.get('arrivals_premium'), 'S': fixed.get('arrivals_standard')}
    pat_fixed = fixed.get('patience') or {}
    svc_fixed = fixed.get('service')

    # ------------------------------------------------------------------
    # Arrivals (calls) and their ids / patience list positions
    # ------------------------------------------------------------------
    # Arrivals of each type earlier in this period (before t_start) are
    # already in the history; they are skipped in the fixed patience lists.
    skip = {'P': 0, 'S': 0}
    for item in today.get('arrivals', []):
        t_a, c_a = float(item[0]), item[1]
        if 0.0 <= t_a < t_start:
            skip[c_a] += 1

    calls = []  # dicts: t, cls, k (index in type's patience list), id
    both_fixed = arr_fixed['P'] is not None and arr_fixed['S'] is not None
    if both_fixed:
        # ids are positions among ALL arrivals of the period (ties: P first)
        fp = sorted(float(x) for x in arr_fixed['P'])
        fs = sorted(float(x) for x in arr_fixed['S'])
        merged = sorted([(t, 0, k) for k, t in enumerate(fp)]
                        + [(t, 1, k) for k, t in enumerate(fs)])
        for pos, (t, o, k) in enumerate(merged):
            if t_start <= t < t_stop:
                calls.append({'t': t, 'cls': 'P' if o == 0 else 'S',
                              'k': k, 'id': pos})
    else:
        cand = []
        for X in ('P', 'S'):
            if arr_fixed[X] is not None:
                lst = sorted(float(x) for x in arr_fixed[X])
                for k, t in enumerate(lst):
                    if t_start <= t < t_stop:
                        cand.append((t, _TYPE_ORDER[X], X, k))
            else:
                # Poisson process with the period's rate, from t_start onward
                rate = float(rates[X][period])
                if rate > 0.0:
                    t = t_start
                    j = 0
                    while True:
                        t += rng.exponential(1.0 / rate)
                        if t >= t_stop:
                            break
                        cand.append((t, _TYPE_ORDER[X], X, skip[X] + j))
                        j += 1
        cand.sort(key=lambda c: (c[0], c[1]))
        for i, (t, _, X, k) in enumerate(cand):
            calls.append({'t': t, 'cls': X, 'k': k, 'id': i})

    def patience_for_call(X, k):
        lst = pat_fixed.get(X)
        if lst is not None and k < len(lst):
            v = lst[k]
            return _INF if v is None else float(v)
        shape, scale = pat_par[X]
        return _weibull_cond(rng, shape, scale)

    # ------------------------------------------------------------------
    # Service requirements
    # ------------------------------------------------------------------
    svc_idx = [0]

    def draw_service():
        if svc_fixed is not None and svc_idx[0] < len(svc_fixed):
            v = float(svc_fixed[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _lognormal_cond(rng, mu, sigma)

    # ------------------------------------------------------------------
    # Initial state
    # ------------------------------------------------------------------
    ids_in = state.get('ids') or {}
    q_default = [-(i + 1) for i in range(len(state['queue']))]
    s_default = [-100, -101, -102]
    qids = ids_in.get('queue') if ids_in.get('queue') is not None else q_default
    sids = ids_in.get('servers') if ids_in.get('servers') is not None else s_default

    queue = []
    for i, q in enumerate(state['queue']):
        arr = float(q['arr'])
        if 'patience' in q:
            pat = _INF if q['patience'] is None else float(q['patience'])
        else:
            shape, scale = pat_par[q['cls']]
            pat = _weibull_cond(rng, shape, scale, w=t_start - arr)
        # A patience that ended before t_start cannot be in a consistent state;
        # such a customer is handled at t_start.
        queue.append({'id': qids[i], 'arr': arr, 'cls': q['cls'],
                      'hang': max(arr + pat, t_start)})

    servers = [None, None, None]
    for a in range(3):
        s = state['servers'][a]
        if s is None:
            continue
        arr = float(s['arr'])
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            total = _lognormal_cond(rng, mu, sigma, e)  # conditional on exceeding e
        total = float(total)
        rem = max(total - e, 0.0)
        servers[a] = {'id': sids[a], 'arr': arr, 'cls': s['cls'],
                      'start': t_start - e, 'total': total,
                      'depart': t_start + rem}

    # ------------------------------------------------------------------
    # Event logs
    # ------------------------------------------------------------------
    events = []
    starts_log = []  # (cls, wait)
    hang_log = []    # (cls, wait)

    def ev(t, name, cid, agent, cls):
        if record:
            events.append((t, name, cid, agent, cls))

    def start_service(a, c, t):
        S = draw_service()
        servers[a] = {'id': c['id'], 'arr': c['arr'], 'cls': c['cls'],
                      'start': t, 'total': S, 'depart': t + S}
        starts_log.append((c['cls'], t - c['arr']))
        ev(t, 'start', c['id'], a + 1, c['cls'])

    def agent_becomes_free(a, t):
        first_S = next((c for c in queue if c['cls'] == 'S'), None)
        first_P = next((c for c in queue if c['cls'] == 'P'), None)
        if first_S is not None and (t - first_S['arr']) >= _STD_PRIORITY_WAIT:
            if first_P is None:
                chosen = first_S
            elif rng.random() < p_std:  # independent Bernoulli draw each time
                chosen = first_S
            else:
                chosen = first_P
        elif first_P is not None:
            chosen = first_P
        else:
            chosen = first_S
        if chosen is None:
            return  # no one waiting: agent stays free
        _remove(queue, chosen)
        start_service(a, chosen, t)

    # ------------------------------------------------------------------
    # Main loop: process every instant t with t_start <= t < t_stop
    # ------------------------------------------------------------------
    ci = 0
    while True:
        t = None
        for s in servers:
            if s is not None and (t is None or s['depart'] < t):
                t = s['depart']
        for c in queue:
            if c['hang'] < _INF and (t is None or c['hang'] < t):
                t = c['hang']
        if ci < len(calls) and (t is None or calls[ci]['t'] < t):
            t = calls[ci]['t']
        if t is None or t >= t_stop:
            break

        # Step 1: service completions at t, agent order 1, 2, 3
        while True:
            any_done = False
            for a in range(3):
                s = servers[a]
                if s is not None and s['depart'] <= t:
                    servers[a] = None
                    ev(t, 'depart', s['id'], a + 1, s['cls'])
                    agent_becomes_free(a, t)
                    any_done = True
            if not any_done:
                break

        # Step 2: hang-ups at t (waiting customers whose patience ends at t)
        for c in list(queue):
            if c['hang'] <= t:
                _remove(queue, c)
                ev(t, 'hangup', c['id'], None, c['cls'])
                hang_log.append((c['cls'], t - c['arr']))

        # Step 3: calls at t, Premium before Standard
        while ci < len(calls) and calls[ci]['t'] == t:
            cl = calls[ci]
            ci += 1
            X = cl['cls']
            pat = patience_for_call(X, cl['k'])
            c = {'id': cl['id'], 'arr': t, 'cls': X, 'hang': t + pat}
            ev(t, 'arrive', c['id'], None, X)
            free = next((a for a in range(3) if servers[a] is None), None)
            if free is not None:
                start_service(free, c, t)
            else:
                queue.append(c)

    # ------------------------------------------------------------------
    # Outputs over the window [t_start, t_stop) (all processed events)
    # ------------------------------------------------------------------
    def mean_or_nan(xs):
        return float(np.mean(xs)) if xs else _NAN

    wP = [w for c, w in starts_log if c == 'P']
    wS = [w for c, w in starts_log if c == 'S']
    hP = sum(1 for c, _ in hang_log if c == 'P')
    hS = sum(1 for c, _ in hang_log if c == 'S')
    leaveP = len(wP) + hP
    leaveS = len(wS) + hS
    y1 = mean_or_nan(wP)
    y2 = mean_or_nan(wS)
    y3 = hP / leaveP if leaveP > 0 else _NAN
    y4 = hS / leaveS if leaveS > 0 else _NAN

    out = {'y': (y1, y2, y3, y4)}
    if record:
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': [None if s is None else
                        {'arr': s['arr'], 'cls': s['cls'],
                         'elapsed': t_stop - s['start'], 'total': s['total']}
                        for s in servers],
            'ids': {'queue': [c['id'] for c in queue],
                    'servers': [None if s is None else s['id'] for s in servers]},
        }
    return out
