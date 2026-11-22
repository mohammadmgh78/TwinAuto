"""Harness simulator for the P01 help desk, with the interface required of the builder.

Written by us (not by an agent) to check the test harness: with THRESHOLD = 3 it is the true
logic, with THRESHOLD = 5 it has the fault given to the builder.
"""
import heapq
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

THRESHOLD = {threshold}
CAPACITY = 8
PERIOD_LEN = 30.0
_PARAMS = json.loads((Path(__file__).resolve().parent / 'params.json').read_text())


def _residual(e, mu, sigma, rng):
    """Remaining service given elapsed e, from the lognormal truncated to (e, inf)."""
    if e <= 0:
        return float(rng.lognormal(mu, sigma))
    p0 = stats.norm.cdf((math.log(e) - mu) / sigma)
    u = p0 + (1 - p0) * rng.random()
    u = min(u, 1 - 1e-12)
    return float(math.exp(mu + sigma * stats.norm.ppf(u))) - e


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=PERIOD_LEN, record=False):
    p = params or _PARAMS
    mu, sigma, rates = p['mu'], p['sigma'], p['rates']
    ids = state.get('ids') or {}
    q_ids = list(ids.get('queue') or [-(i + 1) for i in range(len(state['queue']))])
    s_ids = list(ids.get('servers') or [-100, -101])

    svc = list(fixed['service']) if fixed.get('service') is not None else None
    svc_i = [0]

    def draw():
        if svc is not None and svc_i[0] < len(svc):
            svc_i[0] += 1
            return float(svc[svc_i[0] - 1])
        return float(rng.lognormal(mu, sigma))

    heap, seq = [], itertools.count()
    DEP, ARR = 0, 1
    queue = [(cid, a) for cid, a in zip(q_ids, state['queue'])]
    servers = [None, None]  # dict(cid, arr, start, e0, total)
    for j, s in enumerate(state['servers']):
        if s is None:
            continue
        total = s['total'] if s.get('total') is not None else s['elapsed'] + _residual(s['elapsed'], mu, sigma, rng)
        servers[j] = {'cid': s_ids[j], 'arr': s['arr'], 'start': t_start, 'e0': s['elapsed'], 'total': total}
        heapq.heappush(heap, (t_start + total - s['elapsed'], DEP, next(seq), j))
    if fixed.get('arrivals') is not None:
        for i, a in enumerate(fixed['arrivals']):
            if a >= t_start:
                heapq.heappush(heap, (a, ARR, next(seq), i))
    else:
        t, i = t_start, 0
        while True:
            t += rng.exponential(1.0 / rates[period])
            if t >= t_stop:
                break
            heapq.heappush(heap, (t, ARR, next(seq), i))
            i += 1

    events, sojourns, n_balk = [], [], 0
    busy2 = 0.0
    since2 = t_start if servers[1] is not None else None

    def start(j, now):
        nonlocal since2
        cid, arr = queue.pop(0)
        s = draw()
        servers[j] = {'cid': cid, 'arr': arr, 'start': now, 'e0': 0.0, 'total': s}
        heapq.heappush(heap, (now + s, DEP, next(seq), j))
        events.append((now, 'start', cid, j + 1))
        if j == 1:
            since2 = now

    while heap and heap[0][0] < t_stop:
        now, kind, _, x = heapq.heappop(heap)
        if kind == ARR:
            arr_t = fixed['arrivals'][x] if fixed.get('arrivals') is not None else now
            if len(queue) + sum(s is not None for s in servers) >= CAPACITY:
                n_balk += 1
                events.append((now, 'balk', x, None))
                continue
            events.append((now, 'arrive', x, None))
            queue.append((x, arr_t))
            if servers[0] is None and queue:
                start(0, now)
            if servers[1] is None and len(queue) >= THRESHOLD:
                start(1, now)
        else:
            j = x
            s = servers[j]
            sojourns.append(now - s['arr'])
            events.append((now, 'depart', s['cid'], j + 1))
            servers[j] = None
            if j == 1:
                busy2 += now - since2
                since2 = None
            if j == 0 and servers[0] is None and queue:
                start(0, now)
            if j == 1 and servers[1] is None and len(queue) >= THRESHOLD:
                start(1, now)
    if since2 is not None:
        busy2 += t_stop - since2
    span = max(t_stop - t_start, 1e-12)
    out = {'y': (float(np.mean(sojourns)) if sojourns else float('nan'), busy2 / span), 'n_balk': n_balk}
    if record:
        out['events'] = events
        out['state'] = {
            'queue': [a for _, a in queue],
            'servers': [None if s is None else {'arr': s['arr'], 'elapsed': s['e0'] + t_stop - s['start'],
                                                'total': s['total']} for s in servers],
            'ids': {'queue': [c for c, _ in queue], 'servers': [None if s is None else s['cid'] for s in servers]}}
    return out
