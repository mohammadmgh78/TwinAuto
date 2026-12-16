"""P09 harness simulator (written by us, not by an agent): help desk with a back-office agent who helps on the phones.

Reads config.json next to this file at import. With an empty config it is the true system:
  - agents 1 and 2 are always on the phones; agent 3 does back-office work and is on the phones only
      * while it serves a call, and
      * for LINGER (10) minutes after it finishes a call (it then goes back to the back office);
    agent 3 joins the phones when a call arrives and leaves JOIN (4) or more callers waiting; it then takes the
    caller who has waited longest;
  - a caller who finds an agent on the phones free (and nobody waiting) starts at once with the lowest-numbered one;
    otherwise the caller waits in one queue, first come first served;
  - an agent who finishes a call takes the caller who has waited longest, if any;
  - service is lognormal, mean 3 and CV 0.5 for agents 1 and 2, mean 6 and CV 0.5 for agent 3;
  - at one instant: completions first (agent 1, 2, 3), then arrivals.
Config keys (all optional), one per planted error:
  no_linger       agent 3 leaves the phones as soon as it finishes a call and nobody is waiting (the documents)
  pooled_service  one lognormal for all agents (fit.py pools them; the documents)
Outputs per period over [t_start, t_stop): y1 mean wait of the calls that start; y2 share of those started by agent 3;
y3 share of those that waited more than 2 minutes; y4 time-average number of callers waiting.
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
LINGER, JOIN, LONG = 10.0, 4, 2.0


def _svc(p, j):
    """(mu, sigma) of the lognormal service of agent j (1-3)."""
    if CFG.get('pooled_service'):
        return p['mu'], p['sigma']
    return p['mu_agent'][str(j)], p['sigma_agent'][str(j)]


def _draw_service(p, j, rng):
    mu, sg = _svc(p, j)
    return float(rng.lognormal(mu, sg))


def _residual_service(e, p, j, rng):
    if e <= 0:
        return _draw_service(p, j, rng)
    mu, sg = _svc(p, j)
    lo = ndtr((math.log(e) - mu) / sg)
    u = min(lo + (1 - lo) * rng.random(), 1 - 1e-15)
    return max(math.exp(mu + sg * float(ndtri(u))) - e, 0.0)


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
    svc = fixed.get('service')
    svc = {str(j): list(svc.get(str(j)) or []) for j in (1, 2, 3)} if svc is not None else None
    si = {'1': 0, '2': 0, '3': 0}

    def draw(j):
        k = str(j)
        if svc is not None and si[k] < len(svc[k]):
            si[k] += 1
            return float(svc[k][si[k] - 1])
        return _draw_service(p, j, rng)

    heap, seq = [], itertools.count()
    DEP, ARR = 0, 1
    queue = [{'cid': i, 'arr': c['arr']} for i, c in zip(q_ids, state['queue'])]
    servers = [None] * N
    for j, s in enumerate(state['servers']):
        if s is None:
            continue
        total = s['total'] if s.get('total') is not None else s['elapsed'] + _residual_service(s['elapsed'], p, j + 1, rng)
        servers[j] = {'cid': s_ids[j], 'arr': s['arr'], 'start': t_start, 'e0': s['elapsed'], 'total': total}
        heapq.heappush(heap, (t_start + max(total - s['elapsed'], 0.0), DEP, next(seq), j))
    fa = fixed.get('arrivals')
    arr = sorted(fa) if fa is not None else _poisson(p['rates'][period], rng, t_start, t_stop)
    for cid, a in enumerate(arr):
        if a >= t_start:
            heapq.heappush(heap, (a, ARR, next(seq), cid))
    done3 = [r[0] for r in (state.get('today') or {}).get('completions', []) if r[1] == 3]
    last3 = [done3[-1] if done3 else -math.inf]       # latest completion of agent 3

    events, waits, by3 = [], [], [0]
    area, t_prev = [0.0], [t_start]

    def on_phones(j, now):
        if j < 2:
            return True
        if CFG.get('no_linger'):
            return False
        return now - last3[0] < LINGER

    def start(c, j, now):
        s = draw(j + 1)
        servers[j] = {'cid': c['cid'], 'arr': c['arr'], 'start': now, 'e0': 0.0, 'total': s}
        waits.append(now - c['arr'])
        by3[0] += j == 2
        heapq.heappush(heap, (now + s, DEP, next(seq), j))
        events.append((now, 'start', c['cid'], j + 1))

    while heap and heap[0][0] < t_stop:
        now, kind, _, x = heapq.heappop(heap)
        area[0] += len(queue) * (now - t_prev[0])
        t_prev[0] = now
        if kind == ARR:
            c = {'cid': x, 'arr': now}
            events.append((now, 'arrive', c['cid'], None))
            free = [j for j in range(N) if servers[j] is None and on_phones(j, now)]
            if free and not queue:
                start(c, free[0], now)
            else:
                queue.append(c)
                if len(queue) >= JOIN and servers[2] is None:
                    start(queue.pop(0), 2, now)
        else:
            s = servers[x]
            events.append((now, 'depart', s['cid'], x + 1))
            servers[x] = None
            if x == 2:
                last3[0] = now
            if queue:
                start(queue.pop(0), x, now)
    area[0] += len(queue) * (t_stop - t_prev[0])
    nan = float('nan')
    y = (float(np.mean(waits)) if waits else nan, by3[0] / len(waits) if waits else nan,
         float(np.mean([w > LONG for w in waits])) if waits else nan, area[0] / (t_stop - t_start))
    out = {'y': y}
    if record:
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c['arr']} for c in queue],
            'servers': [None if s is None else {'arr': s['arr'], 'elapsed': s['e0'] + t_stop - s['start'],
                                                'total': s['total']} for s in servers],
            'ids': {'queue': [c['cid'] for c in queue],
                    'servers': [None if s is None else s['cid'] for s in servers]}}
        out['service_used'] = dict(si)
    return out
