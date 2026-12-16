"""Discrete-event simulator of the help desk (see CLAUDE.md, *System description*).

Two servers (1 and 2) and one FCFS queue, capacity 8 in the system.
Server 1 takes the front customer whenever it is free and the queue is
non-empty. Server 2 takes the front customer only when it is free and the
queue holds at least 3 customers. Service requirements are lognormal with
log(S) ~ Normal(mu_log, sigma). Arrivals are piecewise-constant Poisson with
rate lam[period].
"""
import json
import math
import os
from collections import deque

from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

CAPACITY = 8          # max customers in the system
S2_THRESHOLD = 3      # Server 2 starts only if the queue holds at least this many
PERIOD_END = 30.0     # end of a period, minutes
_INF = math.inf
_NAN = float('nan')
_ONE_MINUS = math.nextafter(1.0, 0.0)


def _lognorm_cdf(x, mu_log, sigma):
    """F(x) for the lognormal with log(S) ~ Normal(mu_log, sigma)."""
    if x <= 0.0:
        return 0.0
    return float(ndtr((math.log(x) - mu_log) / sigma))


def _draw_residual_total(elapsed, mu_log, sigma, rng):
    """T = F^-1(F(elapsed) + U (1 - F(elapsed))): lognormal conditioned on T > elapsed."""
    while True:
        u = float(rng.random())
        if 0.0 < u < 1.0:
            break
    fe = _lognorm_cdf(elapsed, mu_log, sigma)
    p = fe + u * (1.0 - fe)
    p = min(p, _ONE_MINUS)
    return math.exp(mu_log + sigma * float(ndtri(p)))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    lam = float(params['lam'][period])
    mu_log = float(params['mu_log'])
    sigma = float(params['sigma'])
    if fixed is None:
        fixed = {}
    fixed_arr = fixed.get('arrivals')
    fixed_serv = fixed.get('service')
    t_start = float(t_start)
    t_stop = float(t_stop)

    events = []                 # (time, event, customer, server)
    intervals = []              # Server 2 busy intervals [begin, end]
    svc_pos = 0                 # next index into fixed_serv
    y1_sum = 0.0
    y1_n = 0
    n_balk = 0

    # ---- ids of the given state -------------------------------------------
    ids_in = state.get('ids') or {}
    q_ids = ids_in.get('queue')
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(state['queue']))]
    s_ids = ids_in.get('servers')
    if s_ids is None:
        s_ids = [-100, -101]

    # ---- the given state at t_start -----------------------------------------
    queue = deque()
    for a, cid in zip(state['queue'], q_ids):
        queue.append({'id': cid, 'arr': float(a)})

    # servers[1], servers[2]; index 0 unused. Each in-service record holds:
    #   id, arr, e0 (service received at t_begin), t_begin, total, dep,
    #   and iv (Server 2 interval, only for Server 2).
    servers = [None, None, None]
    for s in (1, 2):
        g = state['servers'][s - 1]
        if g is None:
            continue
        e = float(g['elapsed'])
        tot = g.get('total')
        if tot is None:
            total = _draw_residual_total(e, mu_log, sigma, rng)
        else:
            total = float(tot)
        rem = max(0.0, total - e)
        srv = {'id': s_ids[s - 1], 'arr': float(g['arr']), 'e0': e,
               't_begin': t_start, 'total': total, 'dep': t_start + rem}
        if s == 2:
            srv['iv'] = [t_start, t_start + rem]
            intervals.append(srv['iv'])
        servers[s] = srv

    # ---- arrival stream ------------------------------------------------------
    arr_list = []               # (time, id), processed in this order
    if fixed_arr is not None:
        for i, t in enumerate(fixed_arr):
            t = float(t)
            if t_start <= t < t_stop:
                arr_list.append((t, i))
    else:
        if lam > 0.0:
            t = t_start
            next_id = 0
            while True:
                t += float(rng.exponential(scale=1.0 / lam))
                if t >= PERIOD_END:
                    break
                if t < t_stop:
                    arr_list.append((t, next_id))
                next_id += 1
    arr_list.sort()
    n_arr = len(arr_list)
    ai = 0

    # ---- helpers -------------------------------------------------------------
    def start(s, cust, t):
        nonlocal svc_pos
        if fixed_serv is not None and svc_pos < len(fixed_serv):
            req = float(fixed_serv[svc_pos])
            svc_pos += 1
        else:
            req = float(rng.lognormal(mean=mu_log, sigma=sigma))
        events.append((t, 'start', cust['id'], s))
        srv = {'id': cust['id'], 'arr': cust['arr'], 'e0': 0.0,
               't_begin': t, 'total': req, 'dep': t + req}
        if s == 2:
            srv['iv'] = [t, t + req]
            intervals.append(srv['iv'])
        servers[s] = srv

    def dispatch(t):
        # (1) Server 1 takes the front customer when free and queue non-empty.
        if servers[1] is None and queue:
            start(1, queue.popleft(), t)
        # (2) Server 2 takes the front customer when free and >= 3 waiting.
        if servers[2] is None and len(queue) >= S2_THRESHOLD:
            start(2, queue.popleft(), t)

    def depart(s, t):
        nonlocal y1_sum, y1_n
        srv = servers[s]
        events.append((t, 'depart', srv['id'], s))
        y1_sum += t - srv['arr']
        y1_n += 1
        if s == 2:
            srv['iv'][1] = t
        servers[s] = None

    # ---- dispatch on the given state, then the event loop -------------------
    if t_stop > t_start:
        dispatch(t_start)

    while True:
        ta = arr_list[ai][0] if ai < n_arr else _INF
        d1 = servers[1]['dep'] if servers[1] is not None else _INF
        d2 = servers[2]['dep'] if servers[2] is not None else _INF
        t = min(ta, d1, d2)
        if t == _INF or t >= t_stop:
            break

        if d1 == t:
            depart(1, t)
        elif d2 == t:
            depart(2, t)
        else:
            _, cid = arr_list[ai]
            ai += 1
            in_sys = len(queue) + (servers[1] is not None) + (servers[2] is not None)
            if in_sys >= CAPACITY:
                events.append((t, 'balk', cid, None))
                n_balk += 1
            else:
                events.append((t, 'arrive', cid, None))
                queue.append({'id': cid, 'arr': t})
        dispatch(t)

    # ---- outputs -------------------------------------------------------------
    y1 = y1_sum / y1_n if y1_n > 0 else _NAN
    if t_stop > t_start:
        busy2 = 0.0
        for b, e in intervals:
            busy2 += max(0.0, min(e, t_stop) - max(b, t_start))
        y2 = busy2 / (t_stop - t_start)
    else:
        y2 = 0.0

    out = {'y': (y1, y2), 'n_balk': int(n_balk)}
    if record:
        def snap(srv):
            if srv is None:
                return None
            return {'arr': srv['arr'],
                    'elapsed': srv['e0'] + (t_stop - srv['t_begin']),
                    'total': srv['total']}
        out['events'] = events
        out['state'] = {
            'queue': [c['arr'] for c in queue],
            'servers': [snap(servers[1]), snap(servers[2])],
            'ids': {'queue': [c['id'] for c in queue],
                    'servers': [servers[1]['id'] if servers[1] else None,
                                servers[2]['id'] if servers[2] else None]},
        }
    return out
