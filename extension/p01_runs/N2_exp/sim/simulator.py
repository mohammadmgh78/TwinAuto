"""P01 harness simulator with switchable planted faults (written by us, not by an agent).

Reads config.json next to this file at import. With an empty config it is the true logic.
Config keys (all optional):
  threshold      Server 2 needs at least this many waiting (true 3)            -> L4
  capacity       balk when this many are in the system (true 8)                -> L1
  count_waiting  capacity counts only waiting customers                        -> L1
  lifo           both servers take the customer at the back of the queue       -> L2
  s2_lifo        Server 2 takes the customer at the back of the queue          -> L2
  s1_min_wait    Server 1 starts only if at least this many are waiting (true 1) -> L3
  s1_no_join     Server 1 is not checked when a customer joins                 -> L3
  s2_slow        service on Server 2 takes this factor longer                  -> timing
  ignore_elapsed a customer in service at a hot start gets its full requirement again -> timing
  drop_on_s2     when Server 2 starts a customer, the next waiting one is lost -> bookkeeping
  balk_to_queue  a balking customer is logged as a balk but still joins the queue -> bookkeeping
  s2_random      Server 2 starts with this probability whenever it may (random decision)
  rate_scale, service_scale   used by fit.py: biased input models
  exp_service    service times are exponential with the fitted mean (true: lognormal)
  uni_service    service times are uniform between the smallest and largest recorded value
"""
import heapq
import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
_PARAMS = json.loads((HERE / 'params.json').read_text())
CFG = json.loads((HERE / 'config.json').read_text()) if (HERE / 'config.json').exists() else {}
THRESHOLD = CFG.get('threshold', 3)
CAPACITY = CFG.get('capacity', 8)
PERIOD_LEN = 30.0


def _residual(e, mu, sigma, rng):
    if e <= 0:
        return float(rng.lognormal(mu, sigma))
    p0 = stats.norm.cdf((math.log(e) - mu) / sigma)
    u = min(p0 + (1 - p0) * rng.random(), 1 - 1e-12)
    return float(math.exp(mu + sigma * stats.norm.ppf(u))) - e


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=PERIOD_LEN, record=False):
    p = params or _PARAMS
    mu, sigma, rates = p['mu'], p['sigma'], p['rates']
    exp_mean = p['svc_mean'] if CFG.get('exp_service') else None
    uni = (p['svc_min'], p['svc_max']) if CFG.get('uni_service') else None
    ids = state.get('ids') or {}
    q_ids = list(ids.get('queue') or [-(i + 1) for i in range(len(state['queue']))])
    s_ids = list(ids.get('servers') or [-100, -101])
    svc = list(fixed['service']) if fixed.get('service') is not None else None
    svc_i = [0]

    def draw():
        if svc is not None and svc_i[0] < len(svc):
            svc_i[0] += 1
            return float(svc[svc_i[0] - 1])
        if uni:
            return float(rng.uniform(*uni))
        return float(rng.exponential(exp_mean)) if exp_mean else float(rng.lognormal(mu, sigma))

    heap, seq = [], itertools.count()
    DEP, ARR = 0, 1
    queue = [(cid, a) for cid, a in zip(q_ids, state['queue'])]
    servers = [None, None]
    for j, s in enumerate(state['servers']):
        if s is None:
            continue
        if s.get('total') is not None:
            total = s['total']
        elif uni:
            total = float(rng.uniform(max(uni[0], s['elapsed']), max(uni[1], s['elapsed'] + 1e-6)))
        elif exp_mean:
            total = s['elapsed'] + float(rng.exponential(exp_mean))   # memoryless
        else:
            total = s['elapsed'] + _residual(s['elapsed'], mu, sigma, rng)
        remaining = total if CFG.get('ignore_elapsed') else total - s['elapsed']
        servers[j] = {'cid': s_ids[j], 'arr': s['arr'], 'start': t_start, 'e0': s['elapsed'],
                      'total': s['elapsed'] + remaining}
        heapq.heappush(heap, (t_start + remaining, DEP, next(seq), j))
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
        back = CFG.get('lifo') or (j == 1 and CFG.get('s2_lifo'))
        cid, arr = queue.pop(-1 if back else 0)
        s = draw()
        if j == 1 and CFG.get('s2_slow'):
            s *= CFG['s2_slow']
        servers[j] = {'cid': cid, 'arr': arr, 'start': now, 'e0': 0.0, 'total': s}
        heapq.heappush(heap, (now + s, DEP, next(seq), j))
        events.append((now, 'start', cid, j + 1))
        if j == 1:
            since2 = now
            if CFG.get('drop_on_s2') and queue:
                queue.pop(0)

    def try_s1(now):
        if servers[0] is None and len(queue) >= CFG.get('s1_min_wait', 1):
            start(0, now)

    def try_s2(now):
        if servers[1] is None and len(queue) >= THRESHOLD:
            if 's2_random' in CFG and rng.random() >= CFG['s2_random']:
                return
            start(1, now)

    while heap and heap[0][0] < t_stop:
        now, kind, _, x = heapq.heappop(heap)
        if kind == ARR:
            arr_t = fixed['arrivals'][x] if fixed.get('arrivals') is not None else now
            n_sys = len(queue) if CFG.get('count_waiting') else len(queue) + sum(s is not None for s in servers)
            if n_sys >= CAPACITY:
                n_balk += 1
                events.append((now, 'balk', x, None))
                if CFG.get('balk_to_queue'):
                    queue.append((x, arr_t))
                continue
            events.append((now, 'arrive', x, None))
            queue.append((x, arr_t))
            if not CFG.get('s1_no_join'):
                try_s1(now)
            try_s2(now)
        else:
            j = x
            s = servers[j]
            sojourns.append(now - s['arr'])
            events.append((now, 'depart', s['cid'], j + 1))
            servers[j] = None
            if j == 1:
                busy2 += now - since2
                since2 = None
                try_s2(now)
            else:
                try_s1(now)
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
