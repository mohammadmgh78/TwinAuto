"""Discrete-event simulator of the three-agent, two-class call centre.

Implements the System description in CLAUDE.md exactly:
  - arrivals: Poisson, piecewise-constant rate per period (fitted in fit.py)
  - service: lognormal(m, s) for customers without a fixed requirement; for a
    customer in service at t_start with unknown total, W is drawn from the
    lognormal conditioned on W > elapsed by inverse transform
  - queue discipline at each departure (k = number of Standard in queue):
      1. H = earliest-arrived Standard; if k >= 1 and t - H.arr >= 5 - 0.5*k, take H
      2. else take the earliest-arrived Premium, if any
      3. else take H
  - events at the same instant: departures (agent order) before arrivals (id order)
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), 'r', encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

N_AGENTS = 3
STANDARD_WAIT_BASE = 5.0   # minutes; threshold for rule 1 is 5 - 0.5 * k
STANDARD_WAIT_STEP = 0.5   # minutes per Standard customer in the queue, k = number of S in queue
_INF = float('inf')
_NAN = float('nan')


class _Cust:
    __slots__ = ('id', 'arr', 'cls', 'start', 'total', 'depart')

    def __init__(self, cid, arr, cls):
        self.id = cid
        self.arr = arr
        self.cls = cls
        self.start = None
        self.total = None
        self.depart = None


def _poisson_times(rng, rate, t0, t1):
    """Arrival times of a Poisson process with the given rate in [t0, t1)."""
    out = []
    if rate <= 0.0 or t1 <= t0:
        return out
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        out.append(t)
    return out


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    lam_p = params['lambda_P']
    lam_s = params['lambda_S']
    ln_m = float(params['lognormal_m'])
    ln_s = float(params['lognormal_s'])

    t_start = float(t_start)
    t_stop = float(t_stop)
    if fixed is None:
        fixed = {}
    fx_p = fixed.get('arrivals_premium')
    fx_s = fixed.get('arrivals_standard')
    fx_svc = fixed.get('service')

    # ---------------- initial state ----------------
    ids = state.get('ids') or {}
    q_ids = ids.get('queue')
    s_ids = ids.get('servers')

    queue = []
    for i, c in enumerate(state['queue']):
        cid = q_ids[i] if q_ids is not None else -(i + 1)
        queue.append(_Cust(cid, float(c['arr']), c['cls']))

    agents = [None] * N_AGENTS
    for k in range(N_AGENTS):
        s = state['servers'][k]
        if s is None:
            continue
        cid = s_ids[k] if s_ids is not None else -100 - k
        elapsed = float(s['elapsed'])
        c = _Cust(cid, float(s['arr']), s['cls'])
        c.start = t_start - elapsed
        if s.get('total') is not None:
            total = float(s['total'])
            c.total = total
            c.depart = t_start + (total - elapsed)
        agents[k] = c

    # Customers in service with unknown total: total W drawn from the lognormal
    # conditioned on W > elapsed, by inverse transform, in agent order at t_start:
    #   u = F(e) + (1 - F(e)) * U,  W = F^{-1}(u),  depart = t_start + (W - e).
    for k in range(N_AGENTS):
        c = agents[k]
        if c is not None and c.depart is None:
            e = t_start - c.start
            f_e = float(ndtr((math.log(e) - ln_m) / ln_s)) if e > 0.0 else 0.0
            u = f_e + (1.0 - f_e) * rng.random()
            w = math.exp(ln_m + ln_s * float(ndtri(u)))
            c.total = w
            c.depart = t_start + (w - e)

    # ---------------- arrivals ----------------
    # arr_list: (time, customer id, cls), sorted by time, Premium first on ties.
    both_fixed = fx_p is not None and fx_s is not None
    if both_fixed:
        allarr = [(float(t), 0, i, 'P') for i, t in enumerate(fx_p)]
        allarr += [(float(t), 1, i, 'S') for i, t in enumerate(fx_s)]
        allarr.sort(key=lambda x: (x[0], x[1], x[2]))
        arr_list = [(t, pos, cls) for pos, (t, _, _, cls) in enumerate(allarr)
                    if t_start <= t < t_stop]
    else:
        if fx_p is not None:
            p_times = [float(t) for t in fx_p if t_start <= float(t) < t_stop]
        else:
            p_times = _poisson_times(rng, lam_p[period], t_start, t_stop)
        if fx_s is not None:
            s_times = [float(t) for t in fx_s if t_start <= float(t) < t_stop]
        else:
            s_times = _poisson_times(rng, lam_s[period], t_start, t_stop)
        merged = [(t, 0, 'P') for t in p_times] + [(t, 1, 'S') for t in s_times]
        merged.sort(key=lambda x: (x[0], x[1]))
        arr_list = [(t, i, cls) for i, (t, _, cls) in enumerate(merged)]

    # ---------------- helpers ----------------
    svc_ptr = 0
    events = [] if record else None
    waits = []  # (cls, wait) for every customer that starts service in the window

    def next_service():
        nonlocal svc_ptr
        if fx_svc is not None and svc_ptr < len(fx_svc):
            w = float(fx_svc[svc_ptr])
            svc_ptr += 1
            return w
        return math.exp(rng.normal(ln_m, ln_s))  # lognormal service requirement

    def start_service(cust, k, t):
        cust.start = t
        cust.total = next_service()
        cust.depart = t + cust.total
        agents[k] = cust
        waits.append((cust.cls, t - cust.arr))
        if record:
            events.append((t, 'start', cust.id, k + 1, cust.cls))

    def choose_from_queue(t):
        """Index in the queue of the customer taken by an agent freed at time t."""
        # h: earliest-arrived Standard; k: number of Standard customers in the queue
        h = None
        k = 0
        for i, c in enumerate(queue):
            if c.cls == 'S':
                if h is None:
                    h = i
                k += 1
        # Rule 1: H waited at least 5 - 0.5*k minutes (k >= 1)
        if h is not None and t - queue[h].arr >= STANDARD_WAIT_BASE - STANDARD_WAIT_STEP * k:
            return h
        # Rule 2: earliest-arrived Premium (FCFS among Premium)
        for i, c in enumerate(queue):
            if c.cls == 'P':
                return i
        # Rule 3: no Premium in queue -> earliest Standard
        return h

    # ---------------- event loop ----------------
    ai = 0
    n_arr = len(arr_list)
    while True:
        dep_k = None
        dep_t = _INF
        for k in range(N_AGENTS):
            c = agents[k]
            if c is not None and c.depart < dep_t:
                dep_t = c.depart
                dep_k = k
        arr_t = arr_list[ai][0] if ai < n_arr else _INF

        if dep_k is not None and dep_t < t_stop and dep_t <= arr_t:
            # departure: free the agent, then apply the queue rules
            t = dep_t
            c = agents[dep_k]
            agents[dep_k] = None
            if record:
                events.append((t, 'depart', c.id, dep_k + 1, c.cls))
            if queue:
                idx = choose_from_queue(t)
                nxt = queue.pop(idx)
                start_service(nxt, dep_k, t)
        elif arr_t < t_stop:
            # arrival
            t, cid, cls = arr_list[ai]
            ai += 1
            cust = _Cust(cid, t, cls)
            if record:
                events.append((t, 'arrive', cid, None, cls))
            idle = None
            for k in range(N_AGENTS):
                if agents[k] is None:
                    idle = k
                    break
            if idle is not None:
                start_service(cust, idle, t)
            else:
                queue.append(cust)
        else:
            break

    # ---------------- outputs ----------------
    w_p = [w for cls, w in waits if cls == 'P']
    w_s = [w for cls, w in waits if cls == 'S']
    y1 = sum(w_p) / len(w_p) if w_p else _NAN
    y2 = sum(w_s) / len(w_s) if w_s else _NAN
    result = {'y': (y1, y2)}

    if record:
        end_queue = [{'arr': c.arr, 'cls': c.cls} for c in queue]
        end_servers = []
        end_server_ids = []
        for k in range(N_AGENTS):
            c = agents[k]
            if c is None:
                end_servers.append(None)
                end_server_ids.append(None)
            else:
                end_servers.append({
                    'arr': c.arr,
                    'cls': c.cls,
                    'elapsed': t_stop - c.start,
                    'total': c.total,
                })
                end_server_ids.append(c.id)
        result['events'] = events
        result['state'] = {
            'queue': end_queue,
            'servers': end_servers,
            'ids': {
                'queue': [c.id for c in queue],
                'servers': end_server_ids,
            },
        }
    return result
