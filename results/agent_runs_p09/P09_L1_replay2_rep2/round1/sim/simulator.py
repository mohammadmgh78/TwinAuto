"""Discrete-event simulation of the help desk.

Implements the Logic of the System description: three agents (1, 2 always on the
phones; 3 joins the phones only under the arrival rule and leaves when nobody
waits at one of his completions), one FCFS queue without limit, non-preemptive
service, and the event ordering (time; completions before arrivals; agents
1, 2, 3 among completions; arrivals in order of arrival).
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

_NAN = float('nan')


def _draw_service(rng, params):
    """Total service requirement S ~ lognormal(mu, sigma)."""
    return float(rng.lognormal(params['service_mu'], params['service_sigma']))


def _draw_total_given_above(rng, e, params):
    """Lognormal total requirement conditioned to exceed the elapsed service e."""
    mu, sigma = params['service_mu'], params['service_sigma']
    f_e = float(norm.cdf((math.log(e) - mu) / sigma)) if e > 0 else 0.0
    u = f_e + (1.0 - f_e) * float(rng.random())
    u = min(max(u, 1e-300), 1.0 - 1e-15)
    total = math.exp(mu + sigma * float(norm.ppf(u)))
    return max(total, e)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True.
    Times are minutes relative to the period start.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    t_start = float(t_start)
    t_stop = float(t_stop)
    rate = float(params['arrival_rate'][int(period)])

    # ---- initial state -------------------------------------------------
    st_ids = state.get('ids')
    if st_ids is None:
        q_ids = [-(i + 1) for i in range(len(state['queue']))]
        s_ids = [-100, -101, -102]
    else:
        q_ids = list(st_ids['queue'])
        s_ids = list(st_ids['servers'])

    queue = [(float(c['arr']), q_ids[i]) for i, c in enumerate(state['queue'])]

    serving = [None, None, None]  # per agent index 0..2: dict or None
    for k, s in enumerate(state['servers']):
        if s is None:
            continue
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            total = _draw_total_given_above(rng, e, params)
        total = float(total)
        start = t_start - e
        serving[k] = {
            'arr': float(s['arr']),
            'cid': s_ids[k],
            'start': start,
            'total': total,
            'end': start + total,
        }

    # ---- arrivals ------------------------------------------------------
    if fixed.get('arrivals') is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed['arrivals'])
                    if t_start <= float(a) < t_stop]
        arr_list.sort()
    else:
        arr_list = []
        if rate > 0:
            t = t_start
            while True:
                t += float(rng.exponential(1.0 / rate))
                if t >= t_stop:
                    break
                arr_list.append((t, len(arr_list)))

    # ---- fixed service requirements -------------------------------------
    svc_fixed = fixed.get('service')
    svc_lists = {0: [], 1: [], 2: []}
    if svc_fixed is not None:
        for k in range(3):
            key = str(k + 1)
            svc_lists[k] = list(svc_fixed.get(key, svc_fixed.get(k + 1, [])))
    svc_pos = [0, 0, 0]

    # ---- simulation state ----------------------------------------------
    events = []
    starts = []  # (time, agent, wait)
    a3_on = serving[2] is not None  # Agent 3 on the phones
    arr_i = 0
    last = t_start
    qarea = 0.0

    def begin(k, t, arr, cid):
        wait = t - arr
        if svc_pos[k] < len(svc_lists[k]):
            S = float(svc_lists[k][svc_pos[k]])
            svc_pos[k] += 1
        else:
            S = _draw_service(rng, params)
        serving[k] = {'arr': arr, 'cid': cid, 'start': t, 'total': S, 'end': t + S}
        events.append((t, 'start', cid, k + 1))
        starts.append((t, k + 1, wait))

    def arrive(t, cid):
        nonlocal a3_on
        events.append((t, 'arrive', cid, None))
        if serving[0] is None:
            begin(0, t, t, cid)
        elif serving[1] is None:
            begin(1, t, t, cid)
        elif a3_on and serving[2] is None:
            begin(2, t, t, cid)
        else:
            queue.append((t, cid))
            if not a3_on and len(queue) >= 4:
                a3_on = True
                arr, c = queue.pop(0)
                begin(2, t, arr, c)

    def depart(k, t):
        nonlocal a3_on
        job = serving[k]
        serving[k] = None
        events.append((t, 'depart', job['cid'], k + 1))
        if queue:
            arr, c = queue.pop(0)
            begin(k, t, arr, c)
        elif k == 2:
            a3_on = False  # Agent 3 returns to the back office

    # ---- event loop ----------------------------------------------------
    while True:
        nxt_c = None
        for k in range(3):
            if serving[k] is not None:
                e_k = serving[k]['end']
                if nxt_c is None or e_k < nxt_c[0]:
                    nxt_c = (e_k, k)
        nxt_a = arr_list[arr_i] if arr_i < len(arr_list) else None

        if nxt_c is not None and nxt_c[0] < t_stop and (nxt_a is None or nxt_c[0] <= nxt_a[0]):
            t, k = nxt_c
            qarea += len(queue) * (t - last)
            last = t
            depart(k, t)
        elif nxt_a is not None and nxt_a[0] < t_stop:
            t, cid = nxt_a
            arr_i += 1
            qarea += len(queue) * (t - last)
            last = t
            arrive(t, cid)
        else:
            break
    qarea += len(queue) * (t_stop - last)

    # ---- outputs -------------------------------------------------------
    n = len(starts)
    if n == 0:
        y1 = y2 = y3 = _NAN
    else:
        waits = [w for _, _, w in starts]
        y1 = float(sum(waits) / n)
        y2 = float(sum(1 for _, a, _ in starts if a == 3) / n)
        y3 = float(sum(1 for w in waits if w > 2.0) / n)
    span = t_stop - t_start
    y4 = float(qarea / span) if span > 0 else _NAN

    out = {'y': (y1, y2, y3, y4)}
    if record:
        out['events'] = [(float(t), ev, cid, ag) for (t, ev, cid, ag) in events]
        servers = []
        s_out_ids = []
        for k in range(3):
            job = serving[k]
            if job is None:
                servers.append(None)
                s_out_ids.append(None)
            else:
                servers.append({'arr': job['arr'],
                                'elapsed': t_stop - job['start'],
                                'total': job['total']})
                s_out_ids.append(job['cid'])
        out['state'] = {
            'queue': [{'arr': a} for a, _ in queue],
            'servers': servers,
            'ids': {'queue': [c for _, c in queue], 'servers': s_out_ids},
        }
    return out
