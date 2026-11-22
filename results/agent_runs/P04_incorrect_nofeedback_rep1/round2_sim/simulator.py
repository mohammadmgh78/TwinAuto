"""Discrete-event simulator of one 30-minute period of the call center.

Dispatch logic (estimated from the event log, see fit.py):
  * Two waiting lines: the Premium line (Premium customers plus the Standard customers
    that are queued as Premium, probability p_upgrade each) and the Standard line.
    Both are FIFO by arrival time.
  * When an agent is free (lowest-numbered first) it takes:
      1. the head of the Standard line if that customer has waited >= cutoff,
      2. otherwise the head of the Premium line,
      3. otherwise the head of the Standard line.
    The cutoff is constant within a day but differs between days; for a period of an
    unknown day it is drawn from the fitted per-day cutoffs.
  * In restricted (busy) periods Agent 3 serves only the Premium line.
  * Service is non-preemptive, lognormal, same for both classes.
"""
import heapq
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS = None
try:
    with open(os.path.join(_HERE, 'params.json')) as _f:
        _PARAMS = json.load(_f)
except (OSError, ValueError):
    _PARAMS = None


def _sample_service(rng, prm):
    ln = prm['service_lognormal']
    return float(rng.lognormal(ln['mu'], ln['sigma']))


def _sample_remaining(rng, prm, elapsed):
    """Remaining service given that `elapsed` minutes were already received."""
    ln = prm['service_lognormal']
    mu, sg = ln['mu'], ln['sigma']
    if elapsed <= 0:
        return float(rng.lognormal(mu, sg))
    z0 = (math.log(elapsed) - mu) / sg
    f0 = float(ndtr(z0))
    u = f0 + (1.0 - f0) * rng.random()
    u = min(max(u, 1e-12), 1 - 1e-12)
    x = math.exp(mu + sg * float(ndtri(u)))
    return max(x - elapsed, 1e-9)


def _poisson_times(rng, rate, T):
    if rate <= 0:
        return []
    n = rng.poisson(rate * T)
    return sorted(rng.uniform(0.0, T, n).tolist())


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    prm = params if params is not None else _PARAMS
    if prm is None:
        raise RuntimeError('no parameters: run sim/fit.py first or pass params')
    T = float(prm.get('T', 30.0))
    nserv = int(prm.get('n_servers', 3))
    period = int(period)
    fixed = fixed or {}
    restricted = period in set(int(p) for p in prm.get('restricted_periods', []))
    p_up = float(prm.get('p_upgrade', 0.0))
    cutoffs = prm.get('cutoffs') or [3.0]
    cutoff = float(cutoffs[int(rng.integers(len(cutoffs)))])

    # ---- arrivals
    arr = []
    for cls, key in (('P', 'arrivals_premium'), ('S', 'arrivals_standard')):
        lst = fixed.get(key)
        if lst is None:
            lst = _poisson_times(rng, prm['arrival_rate'][cls][period], T)
        for a in lst:
            arr.append((float(a), cls))
    arr.sort(key=lambda x: x[0])

    svc_fixed = list(fixed.get('service') or [])
    svc_i = [0]

    def next_service():
        if svc_i[0] < len(svc_fixed):
            v = float(svc_fixed[svc_i[0]])
            svc_i[0] += 1
            return v
        return _sample_service(rng, prm)

    # ---- lines: lists of arrival times (FIFO, kept sorted by arrival)
    pline = []  # Premium line entries: (arr, cls)
    sline = []  # Standard line: arr

    def enqueue(a, cls):
        if cls == 'P' or rng.random() < p_up:
            pline.append((a, cls))
            pline.sort(key=lambda x: x[0])
        else:
            sline.append(a)
            sline.sort()

    qup = prm.get('queue_upgrade_prob')
    for c in (state or {}).get('queue', []) or []:
        a = float(c['arr'])
        if c['cls'] == 'S' and qup:
            # customers already waiting: the longer past the cutoff, the likelier upgraded
            b = int(np.searchsorted(qup['edges'], -a - cutoff))
            if rng.random() < qup['probs'][b]:
                pline.append((a, 'S'))
            else:
                sline.append(a)
        else:
            enqueue(a, c['cls'])
    pline.sort(key=lambda x: x[0]); sline.sort()

    # ---- servers: busy-until time or None
    busy = [None] * nserv
    events = []  # (time, order, kind, data)
    seq = [0]

    def push(t, kind, data):
        seq[0] += 1
        heapq.heappush(events, (t, 0 if kind == 'dep' else 1, seq[0], kind, data))

    servers = (state or {}).get('servers', [None] * nserv) or [None] * nserv
    for j in range(nserv):
        s = servers[j] if j < len(servers) else None
        if s is None:
            continue
        el = float(s.get('elapsed', 0.0) or 0.0)
        tot = s.get('total')
        rem = (float(tot) - el) if tot is not None else _sample_remaining(rng, prm, el)
        rem = max(rem, 0.0)
        busy[j] = rem
        push(rem, 'dep', j)
    for a, cls in arr:
        push(a, 'arr', cls)

    waits = {'P': [], 'S': []}

    def choose(j, t):
        """Return ('P'|'S'line, index) or None for agent j (0-based)."""
        if j == 2 and restricted:
            return ('p', 0) if pline else None
        if sline and t - sline[0] >= cutoff - 1e-12:
            return ('s', 0)
        if pline:
            return ('p', 0)
        if sline:
            return ('s', 0)
        return None

    def dispatch(t):
        for j in range(nserv):
            if busy[j] is not None:
                continue
            ch = choose(j, t)
            if ch is None:
                continue
            if ch[0] == 'p':
                a, cls = pline.pop(0)
            else:
                a = sline.pop(0); cls = 'S'
            if t < T:
                waits[cls].append(t - a)
            d = next_service()
            busy[j] = t + d
            push(t + d, 'dep', j)

    dispatch(0.0)
    while events:
        t, _, _, kind, data = heapq.heappop(events)
        if t >= T:
            break
        if kind == 'dep':
            j = data
            if busy[j] is not None and abs(busy[j] - t) < 1e-9:
                busy[j] = None
        else:
            enqueue(t, data)
        # process all events at the same instant before dispatching
        while events and events[0][0] <= t + 1e-12 and events[0][0] < T:
            t2, _, _, kind2, data2 = heapq.heappop(events)
            if kind2 == 'dep':
                if busy[data2] is not None and abs(busy[data2] - t2) < 1e-9:
                    busy[data2] = None
            else:
                enqueue(t2, data2)
        dispatch(t)

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
