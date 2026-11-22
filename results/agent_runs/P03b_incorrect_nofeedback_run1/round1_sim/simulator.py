"""Discrete-event simulation of one 30-minute period of the call center.

3 agents, one queue, Premium (P) and Standard (S) customers, non-preemptive
lognormal service. Dispatch when an agent frees (lowest-numbered free agent
first): the longest-waiting S customer if it has waited >= cutoff, else the
longest-waiting P customer, else the longest-waiting S customer.
The cutoff varies from day to day (see fit.py); each call draws one cutoff
from the fitted distribution (it is constant within a period/day).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
try:
    with open(_PARAMS_PATH) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _draw_service(rng, mu, sigma):
    return float(np.exp(mu + sigma * rng.standard_normal()))


def _draw_residual(rng, mu, sigma, elapsed):
    """Remaining service time of a lognormal service given it exceeded `elapsed`."""
    if elapsed <= 0:
        return _draw_service(rng, mu, sigma)
    z0 = (math.log(elapsed) - mu) / sigma
    f0 = float(ndtr(z0))
    u = f0 + (1.0 - f0) * rng.random()
    u = min(max(u, 1e-300), 1 - 1e-16)
    if u <= f0:  # numerical guard: far tail
        total = elapsed * (1.0 + 1e-9)
    else:
        total = float(np.exp(mu + sigma * ndtri(u)))
    return max(total - elapsed, 0.0)


def _draw_cutoff(rng, c):
    if c.get('dist') == 'uniform':
        a, b = float(c['a']), float(c['b'])
        return a if b <= a else float(rng.uniform(a, b))
    return float(c.get('value', 3.0))


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    T = float(params.get('period_length', 30.0))
    mu = params['service']['mu']
    sigma = params['service']['sigma']
    fixed = fixed or {}
    period = int(period)

    cutoff = _draw_cutoff(rng, params['cutoff'])

    # --- arrivals
    def arrivals(key, rate):
        given = fixed.get(key)
        if given is not None:
            return sorted(float(a) for a in given)
        n = rng.poisson(rate * T)
        return sorted(rng.uniform(0.0, T, size=n).tolist())

    arr_p = arrivals('arrivals_premium', params['arrival_rate_premium'][period])
    arr_s = arrivals('arrivals_standard', params['arrival_rate_standard'][period])
    arrs = sorted([(a, 0, 'P') for a in arr_p] + [(a, 1, 'S') for a in arr_s])

    # --- service durations for starts in this period
    svc_fixed = list(fixed.get('service') or [])
    k = [0]

    def next_service():
        if k[0] < len(svc_fixed):
            s = float(svc_fixed[k[0]])
        else:
            s = _draw_service(rng, mu, sigma)
        k[0] += 1
        return s

    # --- initial state
    n_srv = len(state.get('servers', [None, None, None]))
    busy = [None] * n_srv  # completion time or None
    for i, s in enumerate(state.get('servers', [])):
        if s is None:
            continue
        el = float(s.get('elapsed', 0.0) or 0.0)
        if s.get('total') is not None:
            rem = max(float(s['total']) - el, 0.0)
        else:
            rem = _draw_residual(rng, mu, sigma, el)
        busy[i] = rem
    qP = [float(c['arr']) for c in state.get('queue', []) if c['cls'] == 'P']
    qS = [float(c['arr']) for c in state.get('queue', []) if c['cls'] == 'S']
    hP = hS = 0  # heads of the FIFO lists

    waits = {'P': [], 'S': []}

    def dispatch(t):
        nonlocal hP, hS
        while (hP < len(qP) or hS < len(qS)):
            free = [i for i, b in enumerate(busy) if b is None]
            if not free:
                return
            i = free[0]
            if hS < len(qS) and t - qS[hS] >= cutoff:
                cls, a = 'S', qS[hS]; hS += 1
            elif hP < len(qP):
                cls, a = 'P', qP[hP]; hP += 1
            else:
                cls, a = 'S', qS[hS]; hS += 1
            waits[cls].append(t - a)
            busy[i] = t + next_service()

    dispatch(0.0)
    ai = 0
    while True:
        tf, jf = math.inf, None
        for i, b in enumerate(busy):
            if b is not None and b < tf:
                tf, jf = b, i
        ta = arrs[ai][0] if ai < len(arrs) else math.inf
        t = min(tf, ta)
        if t > T or t == math.inf:
            break
        if tf <= ta:
            busy[jf] = None
        else:
            _, _, cls = arrs[ai]
            (qP if cls == 'P' else qS).append(ta)
            ai += 1
        dispatch(t)

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
