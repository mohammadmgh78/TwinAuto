"""Discrete-event simulator of the three-agent call centre (Premium / Standard).

Implements the Logic section of the System description exactly:
  * arrival rule (lowest-numbered idle agent, else join the back of the queue);
  * agent-becomes-free rule (1. long-waiting Standard, 2. latest Premium, 3. Standard);
  * same-instant order: agent finishes (increasing agent number) before arrivals
    (Premium before Standard, then customer id);
  * outputs y1, y2 = mean wait of starts in [t_start, t_stop) per type, NaN if none.

Input models: Poisson arrivals with one rate per type and period; exponential service
with one rate mu; exponential remaining service for customers already in service.
"""
import json
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

_NAN = float('nan')
_INF = float('inf')
_N_AGENTS = 3
_STANDARD_WAIT_LIMIT = 5.0  # minutes, rule 1


class _Cust:
    __slots__ = ('id', 'arr', 'cls')

    def __init__(self, cid, arr, cls):
        self.id = cid
        self.arr = arr
        self.cls = cls


class _Busy:
    __slots__ = ('cust', 'start', 'finish', 'total')

    def __init__(self, cust, start, finish, total):
        self.cust = cust
        self.start = start      # time service started (may be before t_start)
        self.finish = finish    # time the customer departs
        self.total = total      # full service requirement (None if unknown)


def _rank(cls):
    # Premium before Standard at equal times
    return 0 if cls == 'P' else 1


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['service_rate'])
    if not 0 <= int(period) < 16:
        raise ValueError('period must be 0..15')
    arr_rate = {
        'P': float(params['arrival_rate']['P'][int(period)]),
        'S': float(params['arrival_rate']['S'][int(period)]),
    }
    fixed = fixed or {}
    fixed_arr = {'P': fixed.get('arrivals_premium'), 'S': fixed.get('arrivals_standard')}
    fixed_svc = fixed.get('service')
    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---- customer ids -------------------------------------------------
    ids = state.get('ids') or {}
    q_ids = ids.get('queue')
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(state['queue']))]
    s_ids = ids.get('servers')
    if s_ids is None:
        s_ids = [(-100 - k) if state['servers'][k] is not None else None
                 for k in range(_N_AGENTS)]

    # ---- initial state ------------------------------------------------
    queue = [_Cust(q_ids[i], float(c['arr']), c['cls'])
             for i, c in enumerate(state['queue'])]

    busy = [None] * _N_AGENTS
    for k in range(_N_AGENTS):
        s = state['servers'][k]
        if s is None:
            continue
        cust = _Cust(s_ids[k], float(s['arr']), s['cls'])
        elapsed = float(s['elapsed'])
        start = t_start - elapsed
        if s.get('total') is not None:
            total = float(s['total'])
            finish = t_start + (total - elapsed)
        else:
            # remaining service: fresh exponential draw, independent of elapsed time
            remaining = rng.exponential(1.0 / mu)
            finish = t_start + remaining
            total = None
        busy[k] = _Busy(cust, start, finish, total)

    # ---- arrivals -----------------------------------------------------
    # pending: list of (time, cls, id) sorted in processing order
    if fixed_arr['P'] is not None and fixed_arr['S'] is not None:
        # both fixed: id = position among all arrivals of the period in time order
        # stable sort: by time, then Premium first; ties within a type keep input order
        merged = []
        for c, lst in (('P', fixed_arr['P']), ('S', fixed_arr['S'])):
            for t in lst:
                merged.append((float(t), _rank(c), c))
        merged.sort(key=lambda x: (x[0], x[1]))
        pending = []
        for pos, (t, _, c) in enumerate(merged):
            if t_start <= t < t_stop:
                pending.append((t, c, pos))
    else:
        raw = []  # (time, cls)
        for c in ('P', 'S'):
            if fixed_arr[c] is not None:
                for t in fixed_arr[c]:
                    t = float(t)
                    if t_start <= t < t_stop:
                        raw.append((t, c))
            else:
                rate = arr_rate[c]
                if rate > 0:
                    t = t_start
                    while True:
                        t += rng.exponential(1.0 / rate)
                        if t >= t_stop:
                            break
                        raw.append((t, c))
        raw.sort(key=lambda x: (x[0], _rank(x[1])))
        # ids: 0, 1, 2, ... for arrivals from t_start on, in time order
        pending = [(t, c, n) for n, (t, c) in enumerate(raw)]

    # ---- helpers ------------------------------------------------------
    events = [] if record else None
    waits = {'P': [], 'S': []}
    svc_idx = [0]

    def next_service():
        if fixed_svc is not None and svc_idx[0] < len(fixed_svc):
            v = float(fixed_svc[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return rng.exponential(1.0 / mu)

    def start_service(cust, k, t):
        req = next_service()
        busy[k] = _Busy(cust, t, t + req, req)
        waits[cust.cls].append(t - cust.arr)
        if events is not None:
            events.append((t, 'start', cust.id, k + 1, cust.cls))

    def select_from_queue(t):
        """Agent-becomes-free rules. Queue is non-empty."""
        s_star = None
        for c in queue:
            if c.cls == 'S' and (s_star is None or (c.arr, c.id) < (s_star.arr, s_star.id)):
                s_star = c
        chosen = None
        if s_star is not None and t - s_star.arr >= _STANDARD_WAIT_LIMIT:   # rule 1
            chosen = s_star
        else:
            latest_p = None
            for c in queue:                                                   # rule 2
                if c.cls == 'P' and (latest_p is None or (c.arr, c.id) > (latest_p.arr, latest_p.id)):
                    latest_p = c
            if latest_p is not None:
                chosen = latest_p
            else:                                                             # rule 3
                chosen = s_star
        queue.remove(chosen)
        return chosen

    # ---- event loop ---------------------------------------------------
    pi = 0
    while True:
        # earliest finish; lowest agent number wins ties
        fin_t = _INF
        fin_k = None
        for k in range(_N_AGENTS):
            b = busy[k]
            if b is not None and b.finish < fin_t:
                fin_t = b.finish
                fin_k = k
        arr_t = pending[pi][0] if pi < len(pending) else _INF

        t_next = min(fin_t, arr_t)
        if t_next >= t_stop or t_next == _INF:
            break

        if fin_t <= arr_t:
            # (a) agent finish at fin_t
            t = fin_t
            k = fin_k
            b = busy[k]
            busy[k] = None
            if events is not None:
                events.append((t, 'depart', b.cust.id, k + 1, b.cust.cls))
            if queue:
                nxt = select_from_queue(t)
                start_service(nxt, k, t)
        else:
            # (b) arrival at arr_t
            t, c, cid = pending[pi]
            pi += 1
            cust = _Cust(cid, t, c)
            if events is not None:
                events.append((t, 'arrive', cid, None, c))
            idle = None
            for k in range(_N_AGENTS):
                if busy[k] is None:
                    idle = k
                    break
            if idle is not None:
                start_service(cust, idle, t)
            else:
                queue.append(cust)

    y1 = sum(waits['P']) / len(waits['P']) if waits['P'] else _NAN
    y2 = sum(waits['S']) / len(waits['S']) if waits['S'] else _NAN
    out = {'y': (y1, y2)}

    if record:
        out['events'] = events
        out_servers = []
        out_server_ids = []
        for k in range(_N_AGENTS):
            b = busy[k]
            if b is None:
                out_servers.append(None)
                out_server_ids.append(None)
            else:
                total = b.total if b.total is not None else b.finish - b.start
                out_servers.append({
                    'arr': b.cust.arr,
                    'cls': b.cust.cls,
                    'elapsed': t_stop - b.start,
                    'total': total,
                })
                out_server_ids.append(b.cust.id)
        out['state'] = {
            'queue': [{'arr': c.arr, 'cls': c.cls} for c in queue],
            'servers': out_servers,
            'ids': {
                'queue': [c.id for c in queue],
                'servers': out_server_ids,
            },
        }
    return out
