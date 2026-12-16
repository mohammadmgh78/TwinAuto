"""P06 harness simulator (written by us, not by an agent): call centre with two customer types and aging.

Reads config.json next to this file at import. With an empty config it is the true system:
  3 agents, one queue, non-preemptive, unlimited queue. A free agent takes
    1. the longest-waiting Standard customer, if it has waited at least the cutoff
       max(FLOOR, BASE - SLOPE * number of Standard customers waiting);
    2. otherwise the longest-waiting Premium customer;
    3. otherwise the longest-waiting Standard customer.
Config keys (all optional), one per planted error:
  fixed_cutoff   the cutoff is this constant
  count_all      the cutoff falls with the number of all waiting customers
  premium_lifo   the most recent Premium customer goes first
  standard_lifo  the most recent Standard customer goes first (when no aging applies)
  top_agent      the highest-numbered free agent starts
  exp_service    service times are exponential with the fitted mean (true: lognormal)
"""
import heapq
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
CFG = json.loads((HERE / 'config.json').read_text()) if (HERE / 'config.json').exists() else {}
_PARAMS = json.loads((HERE / 'params.json').read_text()) if (HERE / 'params.json').exists() else None
PERIOD_LEN, N = 30.0, 3
BASE, SLOPE, FLOOR = 5.0, 0.5, 1.0


def _draw(p, rng):
    if CFG.get('exp_service'):
        return float(rng.exponential(p['svc_mean']))
    return float(rng.lognormal(p['mu'], p['sigma']))


def _residual(e, p, rng):
    if CFG.get('exp_service') or e <= 0:
        return _draw(p, rng)
    lo = ndtr((math.log(e) - p['mu']) / p['sigma'])
    u = min(lo + (1 - lo) * rng.random(), 1 - 1e-15)
    return max(math.exp(p['mu'] + p['sigma'] * float(ndtri(u))) - e, 0.0)


def _poisson(rate, rng, t0, t1):
    out, t = [], t0
    while rate > 0:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        out.append(t)
    return out


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=PERIOD_LEN, record=False):
    p = params or _PARAMS
    ids = state.get('ids') or {}
    q_ids = list(ids.get('queue') or [-(i + 1) for i in range(len(state['queue']))])
    s_ids = list(ids.get('servers') or [-(100 + j) for j in range(N)])
    svc = list(fixed['service']) if fixed.get('service') is not None else None
    si = [0]

    def draw():
        if svc is not None and si[0] < len(svc):
            si[0] += 1
            return float(svc[si[0] - 1])
        return _draw(p, rng)

    heap, seq = [], itertools.count()
    DEP, ARR = 0, 1
    queue = [{'cid': i, 'arr': c['arr'], 'cls': c['cls']} for i, c in zip(q_ids, state['queue'])]
    servers = [None] * N
    for j, s in enumerate(state['servers']):
        if s is None:
            continue
        total = s['total'] if s.get('total') is not None else s['elapsed'] + _residual(s['elapsed'], p, rng)
        servers[j] = {'cid': s_ids[j], 'arr': s['arr'], 'cls': s['cls'], 'start': t_start, 'e0': s['elapsed'],
                      'total': total}
        heapq.heappush(heap, (t_start + max(total - s['elapsed'], 0.0), DEP, next(seq), j))
    fp, fs = fixed.get('arrivals_premium'), fixed.get('arrivals_standard')
    both = fp is not None and fs is not None
    ap = list(fp) if fp is not None else _poisson(p['rates_p'][period], rng, t_start, t_stop)
    as_ = list(fs) if fs is not None else _poisson(p['rates_s'][period], rng, t_start, t_stop)
    arr = sorted([(a, 0, 'P') for a in ap] + [(a, 1, 'S') for a in as_])
    if not both:
        arr = [x for x in arr if x[0] >= t_start]
    for cid, (a, _, cls) in enumerate(arr):
        if a >= t_start:
            heapq.heappush(heap, (a, ARR, next(seq), (cid, cls)))

    events, waits = [], {'P': [], 'S': []}

    def cutoff():
        if 'fixed_cutoff' in CFG:
            return CFG['fixed_cutoff']
        n = len(queue) if CFG.get('count_all') else sum(c['cls'] == 'S' for c in queue)
        return max(FLOOR, BASE - SLOPE * n)

    def pick(now):
        S = [c for c in queue if c['cls'] == 'S']
        P = [c for c in queue if c['cls'] == 'P']
        if S and now - S[0]['arr'] >= cutoff():
            return S[0]
        if P:
            return P[-1] if CFG.get('premium_lifo') else P[0]
        return S[-1] if CFG.get('standard_lifo') else S[0]

    def try_start(now):
        order = range(N - 1, -1, -1) if CFG.get('top_agent') else range(N)
        for j in order:
            if servers[j] is None and queue:
                c = pick(now)
                queue.remove(c)
                s = draw()
                servers[j] = {'cid': c['cid'], 'arr': c['arr'], 'cls': c['cls'], 'start': now, 'e0': 0.0, 'total': s}
                waits[c['cls']].append(now - c['arr'])
                heapq.heappush(heap, (now + s, DEP, next(seq), j))
                events.append((now, 'start', c['cid'], j + 1, c['cls']))

    while heap and heap[0][0] < t_stop:
        now, kind, _, x = heapq.heappop(heap)
        if kind == ARR:
            queue.append({'cid': x[0], 'arr': now, 'cls': x[1]})
            events.append((now, 'arrive', x[0], None, x[1]))
        else:
            s = servers[x]
            events.append((now, 'depart', s['cid'], x + 1, s['cls']))
            servers[x] = None
        try_start(now)
    y = tuple(float(np.mean(waits[c])) if waits[c] else float('nan') for c in 'PS')
    out = {'y': y}
    if record:
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': [None if s is None else {'arr': s['arr'], 'cls': s['cls'],
                                                'elapsed': s['e0'] + t_stop - s['start'], 'total': s['total']}
                        for s in servers],
            'ids': {'queue': [c['cid'] for c in queue],
                    'servers': [None if s is None else s['cid'] for s in servers]}}
        out['service_used'] = si[0]
    return out
