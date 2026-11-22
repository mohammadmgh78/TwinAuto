"""Discrete-event simulator of the call center, one 30-minute period at a time.

Logic inferred from the event log (it differs from the manager's description in three ways):
  * The Standard cutoff is not always 3 minutes: it is fixed within a day but differs between
    days (about 3 to 8 minutes). Each simulated period draws a day cutoff from the fitted days.
  * A share of Standard customers (about 30%) is handled with Premium priority ("flagged"):
    they queue together with Premium customers in one FIFO line. Their waits still count in y2.
  * In the peak periods (3-5 and 10-12), agent 3 serves only Premium and flagged Standard
    customers; it stays idle rather than take another Standard customer.
Dispatch:
  * An arriving customer is served at once by the lowest-numbered idle agent that may serve it.
  * When an agent becomes free it takes (agents 1, 2, and agent 3 outside the peak):
        1. the longest-waiting unflagged Standard customer if they have waited >= cutoff,
        2. otherwise the longest-waiting Premium-priority customer (Premium or flagged Standard),
        3. otherwise the longest-waiting Standard customer.
    Restricted agent 3 takes only step 2.
  * Service is non-preemptive with lognormal durations, the same for both classes.
"""
import json
import math
import os

import numpy as np
from scipy import stats

PERIOD_LEN = 30.0
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT = None
try:
    with open(os.path.join(_HERE, 'params.json')) as f:
        _DEFAULT = json.load(f)
except Exception:
    _DEFAULT = None


def _sample_service(rng, p):
    s = p['service']
    return float(math.exp(s['mu'] + s['sigma'] * rng.standard_normal()))


def _sample_remaining(rng, p, elapsed):
    s = p['service']
    if elapsed <= 0:
        return _sample_service(rng, p)
    z0 = (math.log(elapsed) - s['mu']) / s['sigma']
    f0 = stats.norm.cdf(z0)
    u = f0 + (1.0 - f0) * rng.random()
    u = min(max(u, 1e-12), 1 - 1e-12)
    x = math.exp(s['mu'] + s['sigma'] * stats.norm.ppf(u))
    return max(x - elapsed, 1e-9)


def _poisson_times(rng, rate):
    n = rng.poisson(rate * PERIOD_LEN)
    return sorted(rng.uniform(0, PERIOD_LEN, n).tolist())


def _sample_cutoff(rng, p):
    cuts = p.get('day_cutoffs') or []
    if not cuts:
        return 3.0
    c = cuts[int(rng.integers(len(cuts)))]
    return float(rng.uniform(c['lo'], c['hi']))


def simulate_period(state, period, fixed, rng, params=None):
    p = params if params is not None else _DEFAULT
    fixed = fixed or {}
    restr_list = p.get('agent3_restricted_periods') or [False] * 16
    a3_restricted = bool(restr_list[period])
    q_flag = float(p.get('flag_prob', 0.3))
    cutoff = _sample_cutoff(rng, p)

    arrP = fixed.get('arrivals_premium')
    arrS = fixed.get('arrivals_standard')
    if arrP is None:
        arrP = _poisson_times(rng, p['rate_premium'][period])
    if arrS is None:
        arrS = _poisson_times(rng, p['rate_standard'][period])
    svc_list = fixed.get('service')
    svc_list = list(svc_list) if svc_list is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_list):
            v = svc_list[svc_idx[0]]
            svc_idx[0] += 1
            return float(v)
        return _sample_service(rng, p)

    # queue entries: [arr, cls ('P'/'S'), prio (True = Premium-priority line)]
    queue = []
    for c in state.get('queue', []):
        cls = c['cls']
        prio = True if cls == 'P' else bool(rng.random() < q_flag)
        queue.append([float(c['arr']), cls, prio])

    nserv = len(state.get('servers', [None, None, None]))
    busy_until = [None] * nserv
    for i, s in enumerate(state.get('servers', [])):
        if s is None:
            continue
        e = float(s.get('elapsed', 0.0))
        if s.get('total') is not None:
            rem = max(float(s['total']) - e, 0.0)
        else:
            rem = _sample_remaining(rng, p, e)
        busy_until[i] = rem

    arrivals = [(float(t), 'P') for t in arrP] + [(float(t), 'S') for t in arrS]
    arrivals.sort()

    waits = {'P': [], 'S': []}

    def restricted(i):
        return i == 2 and a3_restricted

    def start(i, t, a, cls):
        waits[cls].append(t - a)
        busy_until[i] = t + next_service()

    def pick(i, t):
        if not restricted(i):
            for j, q in enumerate(queue):
                if not q[2]:
                    if t - q[0] >= cutoff:
                        return j
                    break
        for j, q in enumerate(queue):
            if q[2]:
                return j
        if not restricted(i):
            for j, q in enumerate(queue):
                if not q[2]:
                    return j
        return None

    ai = 0
    while True:
        dep_t, dep_i = None, None
        for i, b in enumerate(busy_until):
            if b is not None and (dep_t is None or b < dep_t):
                dep_t, dep_i = b, i
        arr_t = arrivals[ai][0] if ai < len(arrivals) else None
        if dep_t is not None and dep_t < PERIOD_LEN and (arr_t is None or dep_t <= arr_t):
            t = dep_t
            busy_until[dep_i] = None
            j = pick(dep_i, t)
            if j is not None:
                a, cls, _ = queue.pop(j)
                start(dep_i, t, a, cls)
        elif arr_t is not None and arr_t < PERIOD_LEN:
            t, cls = arrivals[ai]
            ai += 1
            prio = True if cls == 'P' else bool(rng.random() < q_flag)
            free = [i for i, b in enumerate(busy_until)
                    if b is None and (prio or not restricted(i))]
            if free:
                start(free[0], t, t, cls)
            else:
                queue.append([t, cls, prio])
        else:
            break

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
