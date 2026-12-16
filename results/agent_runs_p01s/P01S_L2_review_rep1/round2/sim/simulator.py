"""Discrete-event simulator of the help desk (built from the System description).

Two servers (1: FIFO main agent; 2: FIFO overflow agent that starts only when
>= 3 customers are waiting), one queue, capacity 8 in system, non-preemptive service.
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

CAPACITY = 8              # max customers in system (queue + in service)
SERVER2_THRESHOLD = 3     # Server 2 starts only if at least this many are waiting

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


# ---------------------------------------------------------------- distributions

def _lognorm_cdf(x, mu, sigma):
    if x <= 0:
        return 0.0
    return float(norm.cdf((math.log(x) - mu) / sigma))


def _draw_service(rng, mu, sigma):
    """Fresh full service requirement: lognormal(location 0)."""
    return float(rng.lognormal(mean=mu, sigma=sigma))


def _draw_residual_total(rng, e, mu, sigma):
    """Full requirement T drawn from the lognormal conditioned on T > e (inverse CDF).

    u ~ Uniform(F(e), 1), T = F^{-1}(u). Returns T (the remaining service is T - e).
    """
    Fe = _lognorm_cdf(e, mu, sigma)
    if Fe >= 1.0 - 1e-15:
        return float(e)  # essentially no mass beyond e: treat as finishing now
    while True:
        u = Fe + (1.0 - Fe) * float(rng.random())
        if 0.0 < u < 1.0:
            break
    T = math.exp(mu + sigma * float(norm.ppf(u)))
    return max(T, float(e))


# ---------------------------------------------------------------- simulation

def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    See the System description for the full interface.
    """
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p['service_mu']) if p.get('service_mu') is not None else None
    sigma = float(p['service_sigma']) if p.get('service_sigma') is not None else None

    fixed = fixed or {}
    fixed_arr = fixed.get('arrivals')
    fixed_srv = list(fixed['service']) if fixed.get('service') is not None else None
    srv_pos = 0

    # ---- customer ids
    ids = state.get('ids')
    n_q = len(state['queue'])
    if ids is None:
        q_ids = [-(k + 1) for k in range(n_q)]
        s_ids = [-100, -101]
    else:
        q_ids = list(ids['queue'])
        s_ids = list(ids['servers'])

    # ---- state variables
    queue = deque()
    srv = {1: None, 2: None}          # customer dicts: id, arr, start, total, dep
    events = []
    s2_intervals = []                 # (service start, service end) on Server 2
    y1_times = []                     # time in system of customers departing in window
    n_balk = 0

    for k, a in enumerate(state['queue']):
        queue.append({'id': q_ids[k], 'arr': float(a)})

    for s in (1, 2):
        ss = state['servers'][s - 1]
        if ss is None:
            continue
        e = float(ss['elapsed'])
        if ss.get('total') is None:
            T = _draw_residual_total(rng, e, mu, sigma)
        else:
            T = float(ss['total'])
        start = t_start - e
        dep = t_start + max(0.0, T - e)
        srv[s] = {'id': s_ids[s - 1], 'arr': float(ss['arr']),
                  'start': start, 'total': T, 'dep': dep}
        if s == 2:
            s2_intervals.append((start, dep))

    # ---- arrivals (sorted by time, then by id)
    if fixed_arr is not None:
        arr_list = sorted((float(t), i) for i, t in enumerate(fixed_arr)
                          if t_start <= float(t) < t_stop)
    else:
        lam = p['arrival_rate'][period]
        if lam is None:
            raise ValueError(f'no arrival rate fitted for period {period}')
        arr_list = []
        if lam > 0:
            t = t_start
            k = 0
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t_stop:
                    break
                arr_list.append((t, k))
                k += 1
    n_arr = len(arr_list)
    ai = 0

    def next_service():
        nonlocal srv_pos
        if fixed_srv is not None and srv_pos < len(fixed_srv):
            S = float(fixed_srv[srv_pos])
            srv_pos += 1
            return S
        return _draw_service(rng, mu, sigma)

    def start_service(s, c, t):
        S = next_service()
        c['start'] = t
        c['total'] = S
        c['dep'] = t + S
        srv[s] = c
        if record:
            events.append((t, 'start', c['id'], s))
        if s == 2:
            s2_intervals.append((t, t + S))

    # ---- event loop
    # Key ordering: departures (time, 0, server) before arrivals (time, 1, id).
    while True:
        best = None
        for s in (1, 2):
            c = srv[s]
            if c is not None and c['dep'] < t_stop:
                key = (c['dep'], 0, s)
                if best is None or key < best:
                    best = key
        if ai < n_arr and arr_list[ai][0] < t_stop:
            key = (arr_list[ai][0], 1, arr_list[ai][1])
            if best is None or key < best:
                best = key
        if best is None:
            break

        t, kind, x = best
        check_server2 = False          # event is S2 departure or a customer joining queue
        if kind == 0:
            s = x
            c = srv[s]
            srv[s] = None
            if record:
                events.append((t, 'depart', c['id'], s))
            y1_times.append(t - c['arr'])
            if s == 2:
                check_server2 = True
        else:
            ai += 1
            cid = x
            in_system = len(queue) + (srv[1] is not None) + (srv[2] is not None)
            if in_system >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, 'balk', cid, None))
            else:
                queue.append({'id': cid, 'arr': t})
                if record:
                    events.append((t, 'arrive', cid, None))
                check_server2 = True

        # start rules
        if srv[1] is None and queue:
            start_service(1, queue.popleft(), t)
        if check_server2 and srv[2] is None and len(queue) >= SERVER2_THRESHOLD:
            start_service(2, queue.popleft(), t)

    # ---- outputs over [t_start, t_stop)
    if y1_times:
        y1 = float(sum(y1_times) / len(y1_times))
    else:
        y1 = float('nan')
    if t_stop > t_start:
        busy = 0.0
        for a, b in s2_intervals:
            lo = max(a, t_start)
            hi = min(b, t_stop)
            if hi > lo:
                busy += hi - lo
        y2 = busy / (t_stop - t_start)
    else:
        y2 = float('nan')

    result = {'y': (y1, y2), 'n_balk': int(n_balk)}

    if record:
        def _srv_state(c):
            if c is None:
                return None
            return {'arr': c['arr'], 'elapsed': t_stop - c['start'], 'total': c['total']}

        result['events'] = events
        result['state'] = {
            'queue': [c['arr'] for c in queue],
            'servers': [_srv_state(srv[1]), _srv_state(srv[2])],
            'ids': {
                'queue': [c['id'] for c in queue],
                'servers': [srv[1]['id'] if srv[1] is not None else None,
                            srv[2]['id'] if srv[2] is not None else None],
            },
        }
    return result
