"""Discrete-event simulation of one 30-minute period of the call center."""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, 'params.json')) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

PERIOD_LEN = 30.0


def _poisson_times(rate, rng, T):
    if rate <= 0:
        return []
    n = rng.poisson(rate * T)
    return sorted(rng.uniform(0.0, T, size=n).tolist())


def _draw_service(params, rng):
    s = params['service']
    return float(rng.lognormal(s['mu'], s['sigma']))


def _draw_remaining(params, elapsed, rng):
    """Remaining lognormal service time given the service has already lasted `elapsed`."""
    s = params['service']
    mu, sig = s['mu'], s['sigma']
    if elapsed is None or elapsed <= 0:
        return _draw_service(params, rng)
    if sig <= 0:
        return max(math.exp(mu) - elapsed, 0.0)
    p0 = float(ndtr((math.log(elapsed) - mu) / sig))
    p = p0 + rng.uniform() * (1.0 - p0)
    p = min(max(p, 1e-300), 1.0 - 1e-16)
    total = math.exp(mu + sig * float(ndtri(p)))
    return max(total - elapsed, 0.0)


def _draw_cutoff(params, rng, fixed):
    """The day's cutoff is unknown for future days: draw it from the fitted distribution
    unless it is supplied (fixed['cutoff'] or params['cutoff']['value'])."""
    if fixed.get('cutoff') is not None:
        return float(fixed['cutoff'])
    c = params.get('cutoff', {}) or {}
    if c.get('value') is not None:
        return float(c['value'])
    lo, hi = float(c.get('low', 5.0)), float(c.get('high', 5.0))
    return lo if hi <= lo else float(rng.uniform(lo, hi))


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    T = float(params.get('period_length', PERIOD_LEN))
    period = int(period)

    theta = _draw_cutoff(params, rng, fixed)

    # --- initial state ---
    state = state or {}
    queueP, queueS = [], []  # FIFO lists of arrival times
    for c in state.get('queue') or []:
        (queueP if c['cls'] == 'P' else queueS).append(float(c['arr']))
    queueP.sort()
    queueS.sort()
    servers = list(state.get('servers') or [None, None, None])
    while len(servers) < int(params.get('n_servers', 3)):
        servers.append(None)

    free_at = [None] * len(servers)  # completion time (relative to period start); None = idle
    for i, s in enumerate(servers):
        if s is None:
            continue
        el = float(s.get('elapsed') or 0.0)
        if s.get('total') is not None:
            rem = max(float(s['total']) - el, 0.0)
        else:
            rem = _draw_remaining(params, el, rng)
        free_at[i] = rem

    # --- arrivals ---
    arr = []  # (time, cls)
    for cls, key, rkey in (('P', 'arrivals_premium', 'arrival_rate_premium'),
                           ('S', 'arrivals_standard', 'arrival_rate_standard')):
        if fixed.get(key) is not None:
            times = sorted(float(t) for t in fixed[key])
        else:
            times = _poisson_times(float(params[rkey][period]), rng, T)
        arr.extend((t, cls) for t in times)
    arr.sort(key=lambda x: x[0])

    # --- service durations for customers starting service this period ---
    svc_list = list(fixed['service']) if fixed.get('service') is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_list):
            v = float(svc_list[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _draw_service(params, rng)

    waits = {'P': [], 'S': []}
    now = 0.0

    def pick():
        if queueS and (now - queueS[0]) >= theta:
            return 'S', queueS.pop(0)
        if queueP:
            return 'P', queueP.pop(0)
        if queueS:
            return 'S', queueS.pop(0)
        return None

    def dispatch():
        for i in range(len(free_at)):  # lowest-numbered free agent first
            if free_at[i] is None:
                c = pick()
                if c is None:
                    return
                cls, a = c
                waits[cls].append(now - a)
                free_at[i] = now + next_service()

    for i in range(len(free_at)):
        if free_at[i] is not None and free_at[i] <= 0.0:
            free_at[i] = None
    dispatch()

    ai = 0
    while True:
        dep_t = min((f for f in free_at if f is not None), default=math.inf)
        arr_t = arr[ai][0] if ai < len(arr) else math.inf
        t = min(dep_t, arr_t)
        if t >= T:
            break
        now = t
        if dep_t <= arr_t:
            for i, f in enumerate(free_at):
                if f is not None and f <= now:
                    free_at[i] = None
        else:
            cls = arr[ai][1]
            (queueP if cls == 'P' else queueS).append(now)
            ai += 1
        dispatch()

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
