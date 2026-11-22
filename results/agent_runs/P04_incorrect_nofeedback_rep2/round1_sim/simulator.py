"""Discrete-event simulator of one 30-minute period of the call center."""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, 'params.json')) as _f:
        _DEFAULT = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT = None

PLEN = 30.0


def _mu(prm, wait):
    """Log-mean of the call duration; calls of customers who waited long are longer."""
    step = prm.get('svc_step')
    if step is None or wait is None:
        return prm['svc_mu']
    return prm['svc_mu_hi'] if wait >= step else prm['svc_mu_lo']


def _svc(rng, prm, wait=None):
    return float(math.exp(_mu(prm, wait) + prm['svc_sigma'] * rng.standard_normal()))


def _remaining(elapsed, rng, prm, wait=None):
    """Remaining service time of a lognormal call already in service for `elapsed` min."""
    mu, sg = _mu(prm, wait), prm['svc_sigma']
    if elapsed <= 0:
        return _svc(rng, prm, wait)
    z0 = (math.log(elapsed) - mu) / sg
    F0 = float(ndtr(z0))
    u = F0 + (1.0 - F0) * rng.random()
    u = min(max(u, 1e-15), 1 - 1e-15)
    tot = math.exp(mu + sg * float(ndtri(u)))
    return max(tot - elapsed, 1e-9)


def _arrivals(rate, inv_k, rng):
    lam = rate * PLEN
    if lam <= 0:
        return []
    if inv_k > 1e-6:
        k = 1.0 / inv_k
        lam = lam * rng.gamma(k, 1.0 / k)
    n = rng.poisson(lam)
    return sorted(rng.uniform(0.0, PLEN, n).tolist())


def _not3(arr, period, prm, rng):
    q = prm.get('q_not3', [0.0] * 16)
    p = period + int(math.floor(arr / PLEN))
    p = min(max(p, 0), len(q) - 1)
    return bool(rng.random() < q[p])


def _choose(agent, t, queue, prm, rng):
    """Index in queue of the customer that `agent` (0-based) takes, or None."""
    elig = [i for i, c in enumerate(queue) if not (agent == 2 and c['cls'] == 'S' and c['n3'])]
    if not elig:
        return None
    P = [i for i in elig if queue[i]['cls'] == 'P']
    S = [i for i in elig if queue[i]['cls'] == 'S']
    if not P:
        return min(S, key=lambda i: queue[i]['arr'])
    if not S:
        return min(P, key=lambda i: queue[i]['arr'])
    hp = min(P, key=lambda i: queue[i]['arr'])
    hs = min(S, key=lambda i: queue[i]['arr'])
    c = prm['cutoff'][agent]
    pick_s = (t - queue[hs]['arr']) >= c
    if rng.random() < prm.get('fifo_prob', 0.0):
        pick_s = queue[hs]['arr'] < queue[hp]['arr']
    if rng.random() < prm.get('flip_prob', 0.0):
        pick_s = not pick_s
    return hs if pick_s else hp


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    prm = params if params is not None else _DEFAULT
    fixed = fixed or {}
    nserv = 3

    # ---- initial state ----
    queue = []
    for c in state.get('queue', []):
        queue.append(dict(arr=float(c['arr']), cls=c['cls'],
                          n3=(c['cls'] == 'S' and _not3(float(c['arr']), period, prm, rng))))
    busy_until = [None] * nserv
    for j, s in enumerate(state.get('servers', [None] * nserv)[:nserv]):
        if s is None:
            continue
        e = float(s.get('elapsed', 0.0) or 0.0)
        if s.get('total') is not None:
            rem = max(float(s['total']) - e, 0.0)
        else:
            w0 = (-float(s['arr']) - e) if s.get('arr') is not None else None
            rem = _remaining(e, rng, prm, w0)
        busy_until[j] = rem

    # ---- arrivals ----
    aP = fixed.get('arrivals_premium')
    aS = fixed.get('arrivals_standard')
    if aP is None:
        aP = _arrivals(prm['lam_P'][period], prm.get('inv_k_P', 0.0), rng)
    if aS is None:
        aS = _arrivals(prm['lam_S'][period], prm.get('inv_k_S', 0.0), rng)
    arrs = [(float(a), 'P') for a in aP] + [(float(a), 'S') for a in aS]
    arrs.sort(key=lambda x: x[0])

    svc_fixed = list(fixed.get('service') or [])
    nstart = 0
    waits = {'P': [], 'S': []}

    def start_service(j, t, cust):
        nonlocal nstart
        if nstart < len(svc_fixed):
            d = float(svc_fixed[nstart])
        else:
            d = _svc(rng, prm, t - cust['arr'])
        nstart += 1
        busy_until[j] = t + d
        waits[cust['cls']].append(t - cust['arr'])

    def dispatch(t):
        for j in range(nserv):
            if busy_until[j] is None and queue:
                i = _choose(j, t, queue, prm, rng)
                if i is not None:
                    start_service(j, t, queue.pop(i))

    dispatch(0.0)
    ia = 0
    while True:
        # next departure
        nd, jd = math.inf, -1
        for j in range(nserv):
            if busy_until[j] is not None and busy_until[j] < nd:
                nd, jd = busy_until[j], j
        na = arrs[ia][0] if ia < len(arrs) else math.inf
        t = min(nd, na)
        if t >= PLEN:
            break
        if nd <= na:
            busy_until[jd] = None
        else:
            a, cls = arrs[ia]
            ia += 1
            queue.append(dict(arr=a, cls=cls, n3=(cls == 'S' and _not3(a, period, prm, rng))))
        dispatch(t)

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
