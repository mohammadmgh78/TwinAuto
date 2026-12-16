"""Discrete-event simulator of the two-server help desk.

Implements the *System description* in CLAUDE.md. Times are minutes from the
period start. Events are processed in time order; at equal times the order is
(1) Server 1 completion, (2) Server 2 completion, (3) arrivals in arrival order.
After every processed event the Server 1 start check and then the Server 2
start check are applied.
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')

try:
    with open(_PARAMS_PATH, encoding='utf-8') as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:
    _DEFAULT_PARAMS = None  # run sim/fit.py first, or pass params explicitly

CAPACITY = 8            # max customers in system (balk when 8 are in system)
OVERFLOW_QUEUE = 3      # Server 2 starts only if at least this many are waiting
_INF = math.inf
_EPS = 1e-300


def _draw_service(M, S, rng):
    """Full service requirement T = exp(M + S*Z), Z standard normal."""
    return math.exp(M + S * rng.standard_normal())


def _draw_conditional(elapsed, M, S, rng):
    """Full requirement drawn from the lognormal conditioned on T > elapsed:
    U ~ Uniform(F(elapsed), 1), T = F^{-1}(U), with F the lognormal CDF."""
    if elapsed > 0:
        a = float(ndtr((math.log(elapsed) - M) / S))   # F(elapsed)
    else:
        a = 0.0
    u = a + (1.0 - a) * rng.uniform()
    u = min(max(u, _EPS), 1.0 - 1e-16)                 # guard the tails
    z = float(ndtri(u))                                 # standard normal quantile
    return math.exp(M + S * z)


class _Cust:
    """A customer. For a customer in service, `begin` is the time from which
    service is accounted, `e0` the service already received at `begin`,
    `total` the full requirement and `completion` the completion time."""
    __slots__ = ('id', 'arr', 'begin', 'e0', 'total', 'completion')

    def __init__(self, cid, arr):
        self.id = cid
        self.arr = arr
        self.begin = None
        self.e0 = 0.0
        self.total = None
        self.completion = _INF


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        if _DEFAULT_PARAMS is None:
            raise RuntimeError('sim/params.json not found; run sim/fit.py first')
        params = _DEFAULT_PARAMS
    lam = float(params['arrival_rate'][period])
    M = float(params['service_M'])
    S = float(params['service_S'])

    t_start = float(t_start)
    t_stop = float(t_stop)
    window = t_stop - t_start

    # ---- ids -------------------------------------------------------------
    ids = state.get('ids') or {}
    q_states = state['queue']
    q_ids = ids.get('queue')
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(q_states))]
    s_ids = ids.get('servers')
    if s_ids is None:
        s_ids = [-100, -101]

    # ---- initial state ------------------------------------------------------
    queue = deque()
    for i, a in enumerate(q_states):
        queue.append(_Cust(q_ids[i], float(a)))

    servers = [None, None]
    for k in (0, 1):
        s = state['servers'][k]
        if s is None:
            continue
        cid = s_ids[k] if s_ids[k] is not None else (-100, -101)[k]
        c = _Cust(cid, float(s['arr']))
        c.begin = t_start
        c.e0 = float(s['elapsed'])
        if s.get('total') is None:
            c.total = _draw_conditional(c.e0, M, S, rng)
        else:
            c.total = float(s['total'])
        c.completion = t_start + (c.total - c.e0)
        servers[k] = c

    # ---- arrivals -----------------------------------------------------------
    if fixed.get('arrivals') is not None:
        arr_list = [(float(t), i) for i, t in enumerate(fixed['arrivals'])
                    if float(t) >= t_start]
        arr_list.sort()
    else:
        arr_list = []
        if lam > 0:
            t = t_start
            n = 0
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= t_stop:
                    break
                arr_list.append((t, n))
                n += 1
    n_arr = len(arr_list)
    arr_ptr = 0

    # ---- service requirements for customers starting at or after t_start ----
    fixed_service = fixed.get('service')
    fixed_service = list(fixed_service) if fixed_service is not None else []
    svc_pos = 0

    def next_service():
        nonlocal svc_pos
        if svc_pos < len(fixed_service):
            value = float(fixed_service[svc_pos])
            svc_pos += 1
            return value
        return _draw_service(M, S, rng)

    # ---- bookkeeping --------------------------------------------------------
    events = [] if record else None
    depart_sum = 0.0
    depart_n = 0
    n_balk = 0
    busy2 = 0.0   # Server 2 busy time inside the window

    def start_service(k, c, now):
        c.begin = now
        c.e0 = 0.0
        svc = next_service()
        c.total = svc
        c.completion = now + svc
        servers[k] = c
        if events is not None:
            events.append((now, 'start', c.id, k + 1))

    def start_checks(now):
        # Server 1 check
        if servers[0] is None and queue:
            start_service(0, queue.popleft(), now)
        # Server 2 check (overflow)
        if servers[1] is None and len(queue) >= OVERFLOW_QUEUE:
            start_service(1, queue.popleft(), now)

    # ---- main loop ------------------------------------------------------------
    while True:
        t1 = servers[0].completion if servers[0] is not None else _INF
        t2 = servers[1].completion if servers[1] is not None else _INF
        ta = arr_list[arr_ptr][0] if arr_ptr < n_arr else _INF
        tmin = min(t1, t2, ta)
        if tmin == _INF or tmin >= t_stop:
            break

        if t1 == tmin:
            # (1) completion at Server 1
            c = servers[0]
            servers[0] = None
            if events is not None:
                events.append((tmin, 'depart', c.id, 1))
            depart_sum += tmin - c.arr
            depart_n += 1
        elif t2 == tmin:
            # (2) completion at Server 2
            c = servers[1]
            servers[1] = None
            busy2 += tmin - c.begin
            if events is not None:
                events.append((tmin, 'depart', c.id, 2))
            depart_sum += tmin - c.arr
            depart_n += 1
        else:
            # (3) arrival
            t, cid = arr_list[arr_ptr]
            arr_ptr += 1
            in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if in_system >= CAPACITY:
                n_balk += 1
                if events is not None:
                    events.append((t, 'balk', cid, None))
            else:
                queue.append(_Cust(cid, t))
                if events is not None:
                    events.append((t, 'arrive', cid, None))

        # start checks after every processed event
        start_checks(tmin)

    # ---- end of window --------------------------------------------------------
    if servers[1] is not None:
        busy2 += t_stop - servers[1].begin

    y1 = depart_sum / depart_n if depart_n > 0 else float('nan')
    y2 = busy2 / window if window > 0 else float('nan')

    out = {'y': (y1, y2), 'n_balk': n_balk}
    if record:
        out['events'] = events
        out['state'] = {
            'queue': [c.arr for c in queue],
            'servers': [
                None if sv is None else {
                    'arr': sv.arr,
                    'elapsed': sv.e0 + (t_stop - sv.begin),
                    'total': sv.total,
                }
                for sv in servers
            ],
            'ids': {
                'queue': [c.id for c in queue],
                'servers': [None if sv is None else sv.id for sv in servers],
            },
        }
    return out
