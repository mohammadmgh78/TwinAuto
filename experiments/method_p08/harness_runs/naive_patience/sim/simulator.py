"""P08 harness simulator (written by us, not by an agent): two customer types, customers hang up.

Reads config.json next to this file at import. With an empty config it is the true system:
  - a caller who finds a free agent starts at once with the lowest-numbered free agent;
  - a waiting customer hangs up when its wait reaches its patience (Weibull, shape 2.5, scale per type);
  - a freed agent takes the longest-waiting Standard customer if it has waited at least c minutes, else the
    longest-waiting Premium customer, else the longest-waiting Standard customer;
    c = CUT_LOW if a Standard customer hung up in the last WINDOW minutes, else CUT_HIGH.
Config keys (all optional), one per planted error:
  fixed_cutoff    c is this constant (the documents: 5)
  exp_patience    patience is exponential (the documents), fitted by params 'pat_mean'
  pooled_patience one patience distribution for both types (fit.py pools them)
  exp_service     service is exponential, params 'svc_mean'
Outputs per period: y1, y2 = mean wait of the Premium / Standard customers who start service in the window;
y3, y4 = share of the Premium / Standard customers leaving the queue in the window (start or hang up) who hung up.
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
CUT_HIGH, CUT_LOW, WINDOW = 5.0, 2.0, 10.0


def _draw_service(p, rng):
    if CFG.get('exp_service'):
        return float(rng.exponential(p['svc_mean']))
    return float(rng.lognormal(p['mu'], p['sigma']))


def _residual_service(e, p, rng):
    if e <= 0 or CFG.get('exp_service'):
        return _draw_service(p, rng)
    lo = ndtr((math.log(e) - p['mu']) / p['sigma'])
    u = min(lo + (1 - lo) * rng.random(), 1 - 1e-15)
    return max(math.exp(p['mu'] + p['sigma'] * float(ndtri(u))) - e, 0.0)


def _patience(cls, waited, p, rng):
    """Patience of a customer of type cls who has already waited `waited` minutes (conditional draw)."""
    if CFG.get('exp_patience'):
        return waited + float(rng.exponential(p['pat_mean'][cls]))
    k, lam = p['pat_shape'][cls], p['pat_scale'][cls]
    s0 = (max(waited, 0.0) / lam) ** k                      # cumulative hazard so far
    return lam * (s0 + float(rng.exponential(1.0))) ** (1.0 / k)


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
    pat = fixed.get('patience')
    pat_ix = {'P': 0, 'S': 0}
    si = [0]

    def draw():
        if svc is not None and si[0] < len(svc):
            si[0] += 1
            return float(svc[si[0] - 1])
        return _draw_service(p, rng)

    def new_patience(cls):
        if pat is not None and pat_ix[cls] < len(pat[cls]):
            pat_ix[cls] += 1
            v = pat[cls][pat_ix[cls] - 1]
            return math.inf if v is None else float(v)
        return _patience(cls, 0.0, p, rng)

    heap, seq = [], itertools.count()
    DEP, HANG, ARR = 0, 1, 2
    queue = []
    for i, c in zip(q_ids, state['queue']):
        if pat is not None:
            pa = math.inf if c.get('patience') is None else float(c['patience'])
        else:
            pa = _patience(c['cls'], t_start - c['arr'], p, rng)
        queue.append({'cid': i, 'arr': c['arr'], 'cls': c['cls'], 'pat': pa})
    servers = [None] * N
    for j, s in enumerate(state['servers']):
        if s is None:
            continue
        total = s['total'] if s.get('total') is not None else s['elapsed'] + _residual_service(s['elapsed'], p, rng)
        servers[j] = {'cid': s_ids[j], 'arr': s['arr'], 'cls': s['cls'], 'start': t_start, 'e0': s['elapsed'],
                      'total': total}
        heapq.heappush(heap, (t_start + max(total - s['elapsed'], 0.0), DEP, next(seq), j))
    fp, fs = fixed.get('arrivals_premium'), fixed.get('arrivals_standard')
    both = fp is not None and fs is not None
    ap = list(fp) if fp is not None else _poisson(p['rates_p'][period], rng, t_start, t_stop)
    as_ = list(fs) if fs is not None else _poisson(p['rates_s'][period], rng, t_start, t_stop)
    arr = sorted([(a, 0, 'P') for a in ap] + [(a, 1, 'S') for a in as_])
    # patience of fixed arrivals is consumed in order of arrival within each type, also those before t_start
    for a, _, cls in arr:
        if a < t_start and pat is not None:
            pat_ix[cls] += 1
    if not both:
        arr = [x for x in arr if x[0] >= t_start]
    for cid, (a, _, cls) in enumerate(arr):
        if a >= t_start:
            heapq.heappush(heap, (a, ARR, next(seq), (cid, cls)))
    for c in queue:
        if c['pat'] < math.inf:
            heapq.heappush(heap, (max(c['arr'] + c['pat'], t_start), HANG, next(seq), c['cid']))

    events, waits, gone = [], {'P': [], 'S': []}, {'P': [0, 0], 'S': [0, 0]}   # gone: [starts, hang-ups]
    hang_s = [r[0] for r in (state.get('today') or {}).get('hangups', []) if r[1] == 'S']

    def cutoff(now):
        if 'fixed_cutoff' in CFG:
            return CFG['fixed_cutoff']
        return CUT_LOW if hang_s and now - hang_s[-1] <= WINDOW else CUT_HIGH

    def pick(now):
        S = [c for c in queue if c['cls'] == 'S']
        P = [c for c in queue if c['cls'] == 'P']
        if S and now - S[0]['arr'] >= cutoff(now):
            return S[0]
        return P[0] if P else S[0]

    def start(c, j, now):
        s = draw()
        servers[j] = {'cid': c['cid'], 'arr': c['arr'], 'cls': c['cls'], 'start': now, 'e0': 0.0, 'total': s}
        waits[c['cls']].append(now - c['arr'])
        gone[c['cls']][0] += 1
        heapq.heappush(heap, (now + s, DEP, next(seq), j))
        events.append((now, 'start', c['cid'], j + 1, c['cls']))

    while heap and heap[0][0] < t_stop:
        now, kind, _, x = heapq.heappop(heap)
        if kind == ARR:
            c = {'cid': x[0], 'arr': now, 'cls': x[1], 'pat': new_patience(x[1])}
            events.append((now, 'arrive', c['cid'], None, c['cls']))
            free = [j for j in range(N) if servers[j] is None]
            if free and not queue:
                start(c, free[0], now)
            else:
                queue.append(c)
                if c['pat'] < math.inf:
                    heapq.heappush(heap, (now + c['pat'], HANG, next(seq), c['cid']))
        elif kind == HANG:
            c = next((c for c in queue if c['cid'] == x), None)
            if c is None:
                continue                                    # already started
            queue.remove(c)
            gone[c['cls']][1] += 1
            events.append((now, 'hangup', c['cid'], None, c['cls']))
            if c['cls'] == 'S':
                hang_s.append(now)
        else:
            s = servers[x]
            events.append((now, 'depart', s['cid'], x + 1, s['cls']))
            servers[x] = None
            if queue:
                c = pick(now)
                queue.remove(c)
                start(c, x, now)
    y = tuple(float(np.mean(waits[c])) if waits[c] else float('nan') for c in 'PS') + \
        tuple(gone[c][1] / sum(gone[c]) if sum(gone[c]) else float('nan') for c in 'PS')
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
        out['patience_of'] = {c['cid']: c['pat'] for c in queue}
    return out
