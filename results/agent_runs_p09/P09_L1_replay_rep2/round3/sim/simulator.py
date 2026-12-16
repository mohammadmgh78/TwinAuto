"""Discrete-event simulation of the help desk (one queue, three agents).

Logic follows the System description. Input models: Poisson arrivals with a rate per
period; lognormal service requirements, one distribution for Agents 1 and 2 and a
separate one for Agent 3.
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

PERIOD_LENGTH = 30.0
RETURN_DELAY = 10.0  # minutes Agent 3 stays free on the phones before returning
_HERE = os.path.dirname(os.path.abspath(__file__))


def _load_default_params():
    with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as f:
        return json.load(f)


_DEFAULT_PARAMS = _load_default_params()  # loaded once at import


def _draw_full(rng, mu, sigma):
    """Unconditioned lognormal service requirement."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_full_given_gt(rng, mu, sigma, e):
    """Full requirement from the lognormal distribution conditioned to be > e.

    Inverse-CDF sampling on the normal scale: Z = log(X) normal(mu, sigma),
    z_e = (log e - mu) / sigma, draw Z > z_e with P(Z > z | Z > z_e) = sf(z)/sf(z_e).
    """
    if e <= 0:
        return _draw_full(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    sf_e = norm.sf(z_e)
    v = 1.0 - rng.random()  # in (0, 1]
    if sf_e > 1e-300:
        z = norm.isf(sf_e * v)
    else:  # far tail, where sf underflows: exponential approximation above z_e
        z = z_e + rng.exponential() / z_e
    return math.exp(mu + sigma * z)


def _svc_dist(params, k):
    """(mu, sigma) of the lognormal service distribution of agent k."""
    key = 'agent_3' if k == 3 else 'agents_1_2'
    d = params['service'][key]
    return float(d['mu']), float(d['sigma'])


def _svc_list(fixed_service, k):
    if not fixed_service:
        return []
    values = fixed_service.get(str(k), fixed_service.get(k, []))
    return [float(x) for x in (values or [])]


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True.
    Times are minutes from the period start.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    svc_par = {k: _svc_dist(params, k) for k in (1, 2, 3)}  # (mu, sigma) per agent
    lam = float(params['arrival_rate'][int(period)])

    fixed = fixed or {}
    fixed_arrivals = fixed.get('arrivals')
    fixed_service = fixed.get('service')

    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---- initial state -------------------------------------------------
    today = state.get('today')
    state_queue = list(state.get('queue') or [])
    state_servers = list(state['servers'])
    ids = state.get('ids')
    if ids is None:
        queue_ids = [-(i + 1) for i in range(len(state_queue))]
        server_ids = [(-100 - k) if state_servers[k] is not None else None
                      for k in range(3)]
    else:
        queue_ids = list(ids['queue'])
        server_ids = list(ids['servers'])

    queue = deque()
    for c, cid in zip(state_queue, queue_ids):
        queue.append({'arr': float(c['arr']), 'id': cid})

    # servers[k-1] = None or {'arr', 'id', 'start', 'total', 'end'}; start is the
    # (period-relative) time the call started service, so elapsed = t - start.
    servers = [None, None, None]
    for k in range(3):
        s = state_servers[k]
        if s is None:
            continue
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            # remaining service: full requirement of the serving agent, conditioned > e
            total = _draw_full_given_gt(rng, *svc_par[k + 1], e)
        total = float(total)
        start = t_start - e
        end = max(start + total, t_start)
        servers[k] = {'arr': float(s['arr']), 'id': server_ids[k],
                      'start': start, 'total': total, 'end': end}

    # Agent 3 status at t_start.
    #  - serving: on the phones, no return timer.
    #  - not serving: he is on the phones and free only if he finished a call at
    #    time c with an empty queue, has not started a call since, and his 10-minute
    #    period has not yet ended (c + 10 >= t_start; a return exactly at t_start is
    #    processed in this run). Otherwise he is in the back office.
    #    His last completion comes from today['agents'][2]['last_completion'].
    a3_phones = False
    ret_time = None  # time of the pending return to the back office, if any
    if servers[2] is not None:
        a3_phones = True
    elif today is not None:
        last_c = None
        try:
            last_c = today['agents'][2]['last_completion']
        except (KeyError, IndexError, TypeError):
            last_c = None
        if last_c is not None and last_c + RETURN_DELAY >= t_start:
            a3_phones = True
            ret_time = last_c + RETURN_DELAY

    # ---- arrivals ------------------------------------------------------
    # arrival_list: (time, customer id), in time order, time >= t_start only.
    if fixed_arrivals is not None:
        ordered = sorted(float(a) for a in fixed_arrivals)
        arrival_list = [(a, i) for i, a in enumerate(ordered) if a >= t_start]
    else:
        times = []
        if lam > 0:
            t = t_start
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= PERIOD_LENGTH:
                    break
                times.append(t)
        arrival_list = [(a, i) for i, a in enumerate(times)]
    ai = 0

    # ---- service requirements ------------------------------------------
    svc = {1: _svc_list(fixed_service, 1), 2: _svc_list(fixed_service, 2),
           3: _svc_list(fixed_service, 3)}
    svc_pos = {1: 0, 2: 0, 3: 0}

    def next_requirement(k):
        i = svc_pos[k]
        if i < len(svc[k]):
            svc_pos[k] = i + 1
            return svc[k][i]
        return _draw_full(rng, *svc_par[k])  # distribution of the agent starting the call

    # ---- recording and state -------------------------------------------
    events = [] if record else None
    starts = []  # (time, agent, wait)
    area = 0.0   # integral of queue length over [t_start, t_stop)
    last_t = t_start

    def advance(t):
        nonlocal area, last_t
        area += len(queue) * (t - last_t)
        last_t = t

    def start_service(t, k, cust):
        nonlocal ret_time
        wait = t - cust['arr']
        total = next_requirement(k)
        servers[k - 1] = {'arr': cust['arr'], 'id': cust['id'], 'start': t,
                          'total': total, 'end': t + total}
        if k == 3:
            ret_time = None  # a call started with Agent 3 cancels his 10-minute period
        starts.append((t, k, wait))
        if events is not None:
            events.append((t, 'start', cust['id'], k))

    def on_end(k, t):
        nonlocal ret_time
        advance(t)
        s = servers[k - 1]
        servers[k - 1] = None
        if events is not None:
            events.append((t, 'depart', s['id'], k))
        if queue:
            start_service(t, k, queue.popleft())
        elif k == 3:
            # Agent 3 stays on the phones, free; a 10-minute period starts now.
            ret_time = t + RETURN_DELAY

    def on_return(t):
        # Agent 3 goes back to the office. Not one of the recorded event types.
        nonlocal a3_phones, ret_time
        advance(t)
        a3_phones = False
        ret_time = None

    def on_arrival(cid, t):
        nonlocal a3_phones
        advance(t)
        if events is not None:
            events.append((t, 'arrive', cid, None))
        if not queue:
            free = [k for k in (1, 2) if servers[k - 1] is None]
            if a3_phones and servers[2] is None:
                free.append(3)
            if free:
                start_service(t, min(free), {'arr': t, 'id': cid})
                return
        queue.append({'arr': t, 'id': cid})
        if not a3_phones and len(queue) >= 4:
            a3_phones = True
            start_service(t, 3, queue.popleft())

    # ---- main loop -----------------------------------------------------
    while True:
        # earliest timed event among service ends and Agent 3's return; at the same
        # instant, service ends and returns go in agent order (Agent 3 last).
        te, ke = math.inf, None
        for k in (1, 2, 3):
            s = servers[k - 1]
            if s is not None and s['end'] < te:
                te, ke = s['end'], k
        if ret_time is not None and ret_time < te:
            # return is for Agent 3, so it is processed after any agent 1/2 end at the
            # same instant, and before any Agent 3 end (not possible while free)
            tr = ret_time
        else:
            tr = math.inf
        if tr < te:
            te, ke = tr, 3
        ta = arrival_list[ai][0] if ai < len(arrival_list) else math.inf
        if min(te, ta) >= t_stop:
            break
        if te <= ta:
            if ke == 3 and servers[2] is None and ret_time is not None and te == ret_time:
                on_return(te)
            else:
                on_end(ke, te)  # timed events go before arrivals at the same instant
        else:
            cid = arrival_list[ai][1]
            ai += 1
            on_arrival(cid, ta)

    advance(t_stop)

    # ---- outputs -------------------------------------------------------
    n = len(starts)
    if n == 0:
        y1 = y2 = y3 = float('nan')
    else:
        waits = [w for (_, _, w) in starts]
        y1 = sum(waits) / n
        y2 = sum(1 for (_, k, _) in starts if k == 3) / n
        y3 = sum(1 for w in waits if w > 2.0) / n
    window = t_stop - t_start
    y4 = area / window if window > 0 else float('nan')

    out = {'y': (float(y1), float(y2), float(y3), float(y4))}
    if record:
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c['arr']} for c in queue],
            'servers': [
                None if s is None else {
                    'arr': s['arr'],
                    'elapsed': t_stop - s['start'],
                    'total': s['total'],
                }
                for s in servers
            ],
            'ids': {
                'queue': [c['id'] for c in queue],
                'servers': [None if s is None else s['id'] for s in servers],
            },
        }
    return out
