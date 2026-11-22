"""Discrete-event simulator of one 30-minute period of the call center.

Model (estimated from data, see fit.py):
  * Poisson arrivals per class with period-dependent rates.
  * Lognormal service, same for both classes.
  * A fraction q of Standard callers are routed like Premium (Premium FIFO queue).
    Remaining ("true") Standard callers form the Standard FIFO queue.
  * When an agent becomes free (departure) or a caller arrives, free agents in order
    1,2,3 pick: if the Standard head has waited >= cutoff -> it; else Premium-queue head;
    else Standard head.  In premium-only periods agent 3 takes only the Premium queue
    (else it stays idle until the next event).
  * The cutoff differs by day; each call draws one from the fitted per-day cutoffs.
"""
import heapq
import json
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS = None
try:
    with open(os.path.join(_HERE, 'params.json')) as f:
        _PARAMS = json.load(f)
except Exception:
    _PARAMS = None

PLEN = 30.0


def _svc(rng, mu, sigma):
    return float(np.exp(mu + sigma * rng.standard_normal()))


def _remaining(rng, mu, sigma, elapsed):
    """Remaining service given `elapsed` already received (lognormal truncated below)."""
    if elapsed <= 0:
        return _svc(rng, mu, sigma)
    z0 = (np.log(elapsed) - mu) / sigma
    u0 = norm.cdf(z0)
    if u0 > 1 - 1e-12:
        # extreme tail: use asymptotic exponential-ish tail
        return float(elapsed * sigma ** 2 / max(np.log(elapsed) - mu, 1e-6) * rng.exponential())
    u = u0 + (1 - u0) * rng.random()
    u = min(u, 1 - 1e-15)
    x = float(np.exp(mu + sigma * norm.ppf(u)))
    return max(x - elapsed, 1e-9)


def _poisson_times(rng, rate):
    n = rng.poisson(rate * PLEN)
    return np.sort(rng.random(n) * PLEN).tolist()


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    prm = params if params is not None else _PARAMS
    mu, sigma = prm['svc_mu'], prm['svc_sigma']
    q = prm['q_plike']
    p3_only = bool(prm['p3_premium_only'][period])
    cutoff = float(prm['cutoffs'][rng.integers(len(prm['cutoffs']))])
    fixed = fixed or {}

    arrP = fixed.get('arrivals_premium')
    arrS = fixed.get('arrivals_standard')
    if arrP is None:
        arrP = _poisson_times(rng, prm['rate_P'][period])
    if arrS is None:
        arrS = _poisson_times(rng, prm['rate_S'][period])
    svc_list = list(fixed.get('service') or [])
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_list):
            s = svc_list[svc_idx[0]]
            svc_idx[0] += 1
            return float(s)
        svc_idx[0] += 1
        return _svc(rng, mu, sigma)

    # queues: lists of (arr, cls) in FIFO order
    qP, qS = [], []
    for c in state.get('queue', []):
        if c['cls'] == 'P' or rng.random() < q:
            qP.append((c['arr'], c['cls']))
        else:
            qS.append((c['arr'], c['cls']))
    qP.sort(key=lambda x: x[0])
    qS.sort(key=lambda x: x[0])

    events = []   # (time, order, kind, payload)
    seq = 0
    busy = [False, False, False]
    for k, s in enumerate(state.get('servers', [None, None, None])):
        if s is None:
            continue
        busy[k] = True
        if s.get('total') is not None:
            rem = max(float(s['total']) - float(s['elapsed']), 0.0)
        else:
            rem = _remaining(rng, mu, sigma, float(s['elapsed']))
        heapq.heappush(events, (rem, 0, seq, 'dep', k))
        seq += 1
    for a in arrP:
        heapq.heappush(events, (float(a), 1, seq, 'arr', 'P'))
        seq += 1
    for a in arrS:
        heapq.heappush(events, (float(a), 1, seq, 'arr', 'S'))
        seq += 1

    waits = {'P': [], 'S': []}

    def dispatch(t):
        nonlocal seq
        for k in range(3):
            if busy[k]:
                continue
            pick = None
            if k == 2 and p3_only:
                if qP:
                    pick = qP.pop(0)
            else:
                if qS and t - qS[0][0] >= cutoff:
                    pick = qS.pop(0)
                elif qP:
                    pick = qP.pop(0)
                elif qS:
                    pick = qS.pop(0)
            if pick is None:
                continue
            a, cls = pick
            waits[cls].append(t - a)
            busy[k] = True
            d = next_service()
            if t + d < PLEN:
                heapq.heappush(events, (t + d, 0, seq, 'dep', k))
                seq += 1

    while events:
        t, _, _, kind, x = heapq.heappop(events)
        if t >= PLEN:
            break
        if kind == 'dep':
            busy[x] = False
        else:
            if x == 'P' or rng.random() < q:
                qP.append((t, x))
            else:
                qS.append((t, x))
        dispatch(t)

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
