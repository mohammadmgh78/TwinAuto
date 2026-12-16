"""Discrete-event simulator of the call centre (see CLAUDE.md, System description).

Three agents (1, 2, 3), one unlimited FIFO-by-arrival queue, Premium (P) and
Standard (S) customers. Input models are the ones fitted by sim/fit.py.
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

N_AGENTS = 3
WAIT_LIMIT = 5.0  # minutes: rule 1 threshold
INF = float('inf')


def _poisson_times(rate, t0, t1, rng):
    """Arrival times of a homogeneous Poisson process of `rate` in [t0, t1)."""
    out = []
    if rate <= 0.0:
        return out
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        out.append(t)
    return out


def _total_given_exceeds(mu, sigma, e, rng):
    """Total service time drawn from lognormal(mu, sigma) restricted to values > e.

    With Z = (log X - mu)/sigma ~ N(0,1), X > e  <=>  Z > z_e. Draw V uniform on
    (0, sf(z_e)] and invert the normal survival function: Z = isf(V) has the
    law of Z conditioned on Z > z_e.
    """
    if e <= 0.0:
        return float(rng.lognormal(mu, sigma))
    z_e = (math.log(e) - mu) / sigma
    sf = norm.sf(z_e)
    u = 1.0 - rng.random()  # uniform on (0, 1]
    z = norm.isf(sf * u)
    return float(math.exp(mu + sigma * z))


def _take_customer(queue, now, choice, rng):
    """Agent-takes-a-customer rules. `queue` is in arrival order; returns the removed customer.

    w = wait of the oldest Standard customer (earliest-arrived S) at `now`.
    Rule 1: S waiting and w >= 5 -> oldest S.
    Rule 2: no P waiting -> oldest S.
    Rule 3: P waiting and w < 5 -> oldest S with probability p(w), else oldest P.
    (If P is waiting and no S is waiting, the only customer available is the oldest P.)
    """
    first_s = next((k for k, c in enumerate(queue) if c['cls'] == 'S'), None)
    first_p = next((k for k, c in enumerate(queue) if c['cls'] == 'P'), None)
    # Rule 1
    if first_s is not None and now - queue[first_s]['arr'] >= WAIT_LIMIT:
        return queue.pop(first_s)
    # Rule 2
    if first_p is None:
        return queue.pop(first_s)
    # No Standard waiting: only Premium customers can be taken.
    if first_s is None:
        return queue.pop(first_p)
    # Rule 3
    w = now - queue[first_s]['arr']
    p_std = 1.0 / (1.0 + math.exp(-(choice['a'] + choice['b'] * w)))
    if rng.random() < p_std:
        return queue.pop(first_s)
    return queue.pop(first_p)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['service']['mu'])
    sigma = float(params['service']['sigma'])
    rate_p = float(params['arrival_rate']['premium'][period])
    rate_s = float(params['arrival_rate']['standard'][period])
    choice = params['choice']  # {'a': ..., 'b': ...} for p(w) in rule 3

    fixed = fixed or {}
    fx_p = fixed.get('arrivals_premium')
    fx_s = fixed.get('arrivals_standard')
    fx_service = fixed.get('service')
    fx_service = list(fx_service) if fx_service is not None else None
    svc_pos = [0]  # next unused entry of fx_service

    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---- initial state -------------------------------------------------
    ids_in = state.get('ids') or {}
    queue_in = state['queue']
    servers_in = state['servers']
    q_ids = ids_in.get('queue')
    if q_ids is None:
        q_ids = [-(k + 1) for k in range(len(queue_in))]
    s_ids = ids_in.get('servers')
    if s_ids is None:
        s_ids = [(-100 - a) if servers_in[a] is not None else None for a in range(N_AGENTS)]

    queue = [{'id': int(q_ids[k]), 'cls': c['cls'], 'arr': float(c['arr'])}
             for k, c in enumerate(queue_in)]

    agents = [None] * N_AGENTS  # each: dict(id, cls, arr, start, total, end)
    for a in range(N_AGENTS):
        s = servers_in[a]
        if s is None:
            continue
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            total = _total_given_exceeds(mu, sigma, e, rng)
        else:
            total = float(total)
        agents[a] = {
            'id': int(s_ids[a]),
            'cls': s['cls'],
            'arr': float(s['arr']),
            'start': t_start - e,
            'total': total,
            'end': t_start + (total - e),
        }

    # ---- arrivals in the window [t_start, t_stop) ----------------------
    if fx_p is not None and fx_s is not None:
        # Both given: id = position among all arrivals of the period (P first on ties).
        allp = sorted([(float(t), 0, 'P') for t in fx_p] + [(float(t), 1, 'S') for t in fx_s],
                      key=lambda x: (x[0], x[1]))
        arrivals = [(t, c, i) for i, (t, _, c) in enumerate(allp) if t_start <= t < t_stop]
    else:
        # Some simulated: ids numbered 0, 1, ... from t_start on.
        pts = []
        for cls, order, fx, rate in (('P', 0, fx_p, rate_p), ('S', 1, fx_s, rate_s)):
            if fx is not None:
                times = [float(t) for t in fx]
            else:
                times = _poisson_times(rate, t_start, t_stop, rng)
            pts.extend((t, order, cls) for t in times if t_start <= t < t_stop)
        pts.sort(key=lambda x: (x[0], x[1]))
        arrivals = [(t, c, i) for i, (t, _, c) in enumerate(pts)]

    # ---- helpers --------------------------------------------------------
    events = []
    starts = []  # (time, cls, wait) for customers starting service in the window

    def new_service_time():
        if fx_service is not None and svc_pos[0] < len(fx_service):
            v = float(fx_service[svc_pos[0]])
            svc_pos[0] += 1
            return v
        return float(rng.lognormal(mu, sigma))

    def begin_service(a, cust, t):
        total = new_service_time()
        agents[a] = {'id': cust['id'], 'cls': cust['cls'], 'arr': cust['arr'],
                     'start': t, 'total': total, 'end': t + total}
        starts.append((t, cust['cls'], t - cust['arr']))
        events.append((t, 'start', cust['id'], a + 1, cust['cls']))

    # ---- event loop -----------------------------------------------------
    ai = 0
    n_arr = len(arrivals)
    while True:
        t_c = INF
        for ag in agents:
            if ag is not None and ag['end'] < t_c:
                t_c = ag['end']
        t_a = arrivals[ai][0] if ai < n_arr else INF
        if t_c == INF and t_a == INF:
            break

        if t_c <= t_a:
            # Service completions first, in agent-number order.
            t = t_c
            if t >= t_stop:
                break
            for a in range(N_AGENTS):
                ag = agents[a]
                if ag is None or ag['end'] != t:
                    continue
                events.append((t, 'depart', ag['id'], a + 1, ag['cls']))
                agents[a] = None
                if queue:
                    cust = _take_customer(queue, t, choice, rng)
                    begin_service(a, cust, t)
        else:
            # Arrivals (P before S at equal times, already ordered).
            t = t_a
            if t >= t_stop:
                break
            _, cls, cid = arrivals[ai]
            ai += 1
            events.append((t, 'arrive', cid, None, cls))
            cust = {'id': cid, 'cls': cls, 'arr': t}
            free = next((a for a in range(N_AGENTS) if agents[a] is None), None)
            if free is not None:
                begin_service(free, cust, t)
            else:
                queue.append(cust)

    # ---- outputs --------------------------------------------------------
    def mean_wait(cls):
        ws = [w for (_, c, w) in starts if c == cls]
        return float(np.mean(ws)) if ws else float('nan')

    result = {'y': (mean_wait('P'), mean_wait('S'))}

    if record:
        servers = []
        s_ids_out = []
        for ag in agents:
            if ag is None:
                servers.append(None)
                s_ids_out.append(None)
            else:
                servers.append({'arr': ag['arr'], 'cls': ag['cls'],
                                'elapsed': t_stop - ag['start'], 'total': ag['total']})
                s_ids_out.append(ag['id'])
        result['events'] = events
        result['state'] = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': servers,
            'ids': {'queue': [c['id'] for c in queue], 'servers': s_ids_out},
        }
    return result
