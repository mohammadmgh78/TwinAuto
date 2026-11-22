"""Discrete-event simulator of the call center, one 30-minute period at a time.

Model (estimated from data/history.jsonl, see sim/fit.py):
- 3 agents, single queue, Premium (P) and Standard (S) customers.
- Dispatch when an agent becomes free (lowest-numbered free agent first):
  1. longest-waiting present S if it has waited >= cutoff (3 min),
  2. else longest-waiting P,
  3. else longest-waiting present S.
- Agent 2 (index 1) takes a break: starts no new call between minute
  break_start and break_end of the day (finishes the call in progress).
- Service: lognormal. log-mean = mu[agent] + d_wait*[customer waited >= wait_thr]
  (same for both classes), common sigma. Agent 3 is markedly slower.
- Standard customers are impatient (exponential patience). When patience
  runs out they hang up; with probability p_retry they call back after an
  exponential delay (keeping their original arrival time, and they are still
  listed in the queue while away); otherwise they are lost for good.
  Premium customers never hang up. Standard customers listed in the initial
  queue may currently be away (sampled from the same on/off process).
  Optional abandon['return_priority'] (default off; not supported by the data)
  serves returning callers first.
- Arrivals: Poisson, piecewise-constant rate per half-hour period and class.
"""
import json
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
try:
    with open(_PARAMS_PATH) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except Exception:  # pragma: no cover
    _DEFAULT_PARAMS = None

T_PERIOD = 30.0
EPS = 1e-9


def _norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def _logmean(params, agent, wait):
    s = params['service']
    m = s['mu'][agent]
    if wait >= s['wait_thr'] - EPS:
        m += s['d_wait']
    return m


def _sample_service(params, agent, wait, rng):
    return float(np.exp(rng.normal(_logmean(params, agent, wait), params['service']['sigma'])))


def _sample_residual(params, agent, wait, elapsed, rng):
    """Remaining service time given that `elapsed` minutes were already received."""
    m = _logmean(params, agent, wait)
    sg = params['service']['sigma']
    if elapsed <= 0:
        return float(np.exp(rng.normal(m, sg)))
    z0 = (math.log(elapsed) - m) / sg
    p0 = _norm_sf(z0)
    if p0 < 1e-12:
        return float(rng.exponential(0.5))
    # inverse-cdf sampling of Z conditional on Z > z0
    u = rng.uniform(0.0, 1.0)
    from scipy.special import ndtri  # local import keeps module import light
    q = 1.0 - p0 * (1.0 - u)
    q = min(max(q, 1e-15), 1 - 1e-15)
    z = float(ndtri(q))
    z = max(z, z0)
    return max(float(math.exp(m + sg * z)) - elapsed, 1e-6)


def _poisson_times(rate, rng):
    if rate <= 0:
        return []
    n = rng.poisson(rate * T_PERIOD)
    return sorted(rng.uniform(0.0, T_PERIOD, n).tolist())


def simulate_period(state, period, fixed, rng, params=None):
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    return {'y': _run(state, period, fixed, rng, params)['y']}


def _run(state, period, fixed, rng, params=None):
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    cutoff = params['dispatch']['cutoff']
    ab = params['abandon']
    theta = ab['rate_S']          # patience rate of Standard customers (1/min)
    p_retry = ab['p_retry']
    retry_mean = ab['retry_mean']
    brk = params.get('break', {'agent': 1, 'start': 150.0, 'end': 210.0})
    t0_abs = T_PERIOD * period

    def unavailable(i, t):
        if brk is None or i != brk['agent']:
            return False
        a = t0_abs + t
        return brk['start'] - EPS <= a < brk['end'] - EPS

    # ---- arrivals
    ap = fixed.get('arrivals_premium')
    as_ = fixed.get('arrivals_standard')
    if ap is None:
        ap = _poisson_times(params['arrivals']['P'][period], rng)
    if as_ is None:
        as_ = _poisson_times(params['arrivals']['S'][period], rng)
    arrivals = sorted([(float(a), 'P') for a in ap] + [(float(a), 'S') for a in as_])

    svc_fixed = fixed.get('service')
    svc_fixed = list(svc_fixed) if svc_fixed is not None else []
    k_svc = [0]

    # ---- customers: dict with arr, cls, present, deadline, ret
    def new_customer(arr, cls, now):
        c = {'arr': arr, 'cls': cls, 'present': True, 'deadline': math.inf, 'ret': math.inf}
        if cls == 'S' and theta > 0:
            c['deadline'] = now + rng.exponential(1.0 / theta)
        return c

    def init_status(c):
        """Sample whether a listed Standard customer is currently away (hung up and
        waiting to call back), using the on/off patience-retry process run from the
        arrival up to now, conditioned on the customer not being lost."""
        w = -c['arr']
        if c['cls'] != 'S' or theta <= 0 or p_retry <= 0 or w <= 0 or not ab.get('init_away', True):
            return
        for _ in range(200):
            tt = 0.0
            present = True
            lostflag = False
            while True:
                if present:
                    d = rng.exponential(1.0 / theta)
                    if tt + d > w:
                        break
                    tt += d
                    if rng.uniform() < p_retry:
                        present = False
                    else:
                        lostflag = True
                        break
                else:
                    d = rng.exponential(retry_mean)
                    if tt + d > w:
                        break
                    tt += d
                    present = True
            if not lostflag:
                if not present:
                    c['present'] = False
                    c['deadline'] = math.inf
                    c['ret'] = rng.exponential(retry_mean)
                return

    queue = []
    for c in state.get('queue', []):
        cc = new_customer(float(c['arr']), c['cls'], 0.0)
        init_status(cc)
        queue.append(cc)

    free = [0.0, 0.0, 0.0]
    for i, s in enumerate(state.get('servers', [None, None, None])):
        if s is None:
            free[i] = 0.0
            continue
        if s.get('total') is not None:
            rem = float(s['total']) - float(s['elapsed'])
        else:
            wait = -float(s['elapsed']) - float(s['arr'])
            rem = _sample_residual(params, i, wait, float(s['elapsed']), rng)
        free[i] = max(rem, 0.0)

    waits = {'P': [], 'S': []}
    lost = [0]
    t = 0.0
    ai = 0

    def next_duration(agent, wait):
        k = k_svc[0]
        k_svc[0] += 1
        if k < len(svc_fixed):
            return float(svc_fixed[k])
        return _sample_service(params, agent, wait, rng)

    ret_first = bool(ab.get('return_priority', False))

    def pick(now):
        if ret_first:
            for c in queue:
                if c['present'] and c.get('returned'):
                    return c
        S = None
        P = None
        for c in queue:
            if not c['present']:
                continue
            if c['cls'] == 'S':
                if S is None:
                    S = c
            elif P is None:
                P = c
            if S is not None and P is not None:
                break
        if S is not None and now - S['arr'] >= cutoff - EPS:
            return S
        if P is not None:
            return P
        return S

    while True:
        # dispatch at time t
        while True:
            idle = [i for i in range(3) if free[i] <= t + EPS and not unavailable(i, t)]
            if not idle:
                break
            c = pick(t)
            if c is None:
                break
            i = idle[0]
            queue.remove(c)
            w = t - c['arr']
            waits[c['cls']].append(w)
            free[i] = t + next_duration(i, w)

        # next event
        cand = T_PERIOD
        if ai < len(arrivals):
            cand = min(cand, arrivals[ai][0])
        for f in free:
            if f > t + EPS:
                cand = min(cand, f)
        # break end inside period
        if brk is not None:
            be = brk['end'] - t0_abs
            if t + EPS < be < T_PERIOD:
                cand = min(cand, be)
        for c in queue:
            if c['present']:
                if c['deadline'] > t + EPS:
                    cand = min(cand, c['deadline'])
            else:
                if c['ret'] > t + EPS:
                    cand = min(cand, c['ret'])
        if cand >= T_PERIOD:
            break
        t = cand
        # process abandonment / returns at time t
        for c in list(queue):
            if c['present'] and c['deadline'] <= t + EPS:
                if rng.uniform() < p_retry:
                    c['present'] = False
                    c['ret'] = t + rng.exponential(retry_mean)
                    c['deadline'] = math.inf
                else:
                    queue.remove(c)
                    lost[0] += 1
            elif (not c['present']) and c['ret'] <= t + EPS:
                c['present'] = True
                c['returned'] = True
                c['ret'] = math.inf
                c['deadline'] = t + rng.exponential(1.0 / theta) if theta > 0 else math.inf
        while ai < len(arrivals) and arrivals[ai][0] <= t + EPS:
            a, cl = arrivals[ai]
            ai += 1
            queue.append(new_customer(a, cl, t))
        queue.sort(key=lambda c: c['arr'])

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2), 'nstart': k_svc[0], 'qlen': len(queue), 'lost': lost[0],
            'qS': sum(1 for c in queue if c['cls'] == 'S'), 'qP': sum(1 for c in queue if c['cls'] == 'P')}
