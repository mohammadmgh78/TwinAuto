"""Discrete-event simulator of one 30-minute period of the call center."""
import json, os, heapq, math
import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    _PARAMS = json.load(open(os.path.join(_HERE, 'params.json')))
except Exception:
    _PARAMS = None

T_END = 30.0


def _remaining(elapsed, mu, sig, rng):
    """Remaining service of a lognormal(mu, sig) call given elapsed time."""
    if elapsed <= 0:
        return float(np.exp(mu + sig * rng.standard_normal()))
    z0 = (math.log(elapsed) - mu) / sig
    p0 = norm.cdf(z0)
    u = p0 + (1 - p0) * rng.random()
    u = min(max(u, 1e-12), 1 - 1e-12)
    tot = math.exp(mu + sig * norm.ppf(u))
    return max(tot - elapsed, 1e-9)


def simulate_period(state, period, fixed, rng, params=None):
    p = params if params is not None else _PARAMS
    mu, sig = p['mu'], p['sigma']
    cut = float(p['cutoffs'][rng.integers(len(p['cutoffs']))])
    p3, q3 = p['p3'], p['q3']
    fixed = fixed or {}

    # arrivals
    arr = []
    for cls, key, lam in (('P', 'arrivals_premium', p['lamP']), ('S', 'arrivals_standard', p['lamS'])):
        a = fixed.get(key)
        if a is None:
            n = rng.poisson(lam[period])
            a = np.sort(rng.uniform(0, T_END, n)).tolist()
        arr += [(float(t), cls) for t in a]
    arr.sort()
    svc_list = list(fixed.get('service') or [])
    svc_idx = [0]

    def new_service():
        if svc_idx[0] < len(svc_list):
            v = float(svc_list[svc_idx[0]]); svc_idx[0] += 1; return v
        svc_idx[0] += 1
        return float(np.exp(mu + sig * rng.standard_normal()))

    ev = []  # (time, order, type, data)
    cnt = 0
    for t, c in arr:
        ev.append((t, 1, cnt, 'arr', c)); cnt += 1
    busy = [False] * 3
    for j, s in enumerate(state['servers']):
        if s is None:
            continue
        busy[j] = True
        if s.get('total') is not None:
            rem = max(float(s['total']) - float(s['elapsed']), 0.0)
        else:
            rem = _remaining(float(s['elapsed']), mu, sig, rng)
        ev.append((rem, 0, cnt, 'dep', j)); cnt += 1
    heapq.heapify(ev)
    queue = [(float(q['arr']), q['cls']) for q in state['queue']]
    waits = {'P': [], 'S': []}

    def start(j, item, t):
        queue.remove(item)
        busy[j] = True
        waits[item[1]].append(t - item[0])
        nonlocal cnt
        heapq.heappush(ev, (t + new_service(), 0, cnt, 'dep', j)); cnt += 1

    def dispatch(t):
        for j in range(3):
            if busy[j] or not queue:
                continue
            S = [q for q in queue if q[1] == 'S']
            P = [q for q in queue if q[1] == 'P']
            if j < 2:
                if S and t - S[0][0] >= cut:
                    start(j, S[0], t)
                elif P:
                    start(j, P[0], t)
                else:
                    start(j, S[0], t)
            else:
                if P and S:
                    if t - S[0][0] >= cut and rng.random() < p3:
                        start(j, S[0], t)
                    else:
                        start(j, P[0], t)
                elif P:
                    start(j, P[0], t)
                else:
                    if rng.random() < q3:
                        start(j, S[0], t)

    while ev:
        t, _, _, typ, d = heapq.heappop(ev)
        if t >= T_END:
            break
        if typ == 'arr':
            queue.append((t, d))
        else:
            busy[d] = False
        # process all events at the same time before dispatching
        while ev and ev[0][0] == t:
            t2, _, _, typ2, d2 = heapq.heappop(ev)
            if typ2 == 'arr':
                queue.append((t2, d2))
            else:
                busy[d2] = False
        queue.sort(key=lambda q: q[0])
        dispatch(t)

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
