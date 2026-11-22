"""Discrete-event simulation of one 30-minute period of the call center."""
import heapq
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


def _poisson_times(rate, T, rng):
    n = rng.poisson(rate * T)
    return np.sort(rng.uniform(0.0, T, size=n)).tolist()


def _residual_service(elapsed, mu, sigma, rng):
    """Remaining service time of a lognormal service given 'elapsed' already received."""
    if elapsed <= 0:
        return float(np.exp(mu + sigma * rng.standard_normal()))
    z_e = (math.log(elapsed) - mu) / sigma
    sf_e = ndtr(-z_e)                      # P(S > elapsed)
    u = rng.uniform() * sf_e               # uniform on (0, sf_e)
    if u <= 0.0:
        u = 1e-300
    z = -ndtri(u)                          # inverse survival
    z = max(z, z_e)
    return float(math.exp(mu + sigma * z)) - elapsed


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    if params is None:
        params = _DEFAULT_PARAMS
    T = float(params.get('period_len', 30.0))
    mu = params['service_mu']
    sigma = params['service_sigma']
    slope = params.get('threshold_slope', 0.5)
    tmin = params.get('threshold_min', 1.0)
    fixed = fixed or {}

    theta = rng.uniform(params.get('theta_low', 3.0), params.get('theta_high', 7.0))

    # ---- arrivals
    ap = fixed.get('arrivals_premium')
    if ap is None:
        ap = _poisson_times(params['rate_premium'][period], T, rng)
    as_ = fixed.get('arrivals_standard')
    if as_ is None:
        as_ = _poisson_times(params['rate_standard'][period], T, rng)

    svc_list = fixed.get('service')
    svc_list = list(svc_list) if svc_list is not None else []
    svc_idx = [0]

    def next_service():
        i = svc_idx[0]
        svc_idx[0] += 1
        if i < len(svc_list):
            return float(svc_list[i])
        return float(np.exp(mu + sigma * rng.standard_normal()))

    # ---- events: (time, kind_order, seq, kind, payload); departures before arrivals at ties
    ev = []
    seq = 0
    servers = list(state.get('servers', [None, None, None]))
    nsrv = len(servers)
    busy = [False] * nsrv
    for k, s in enumerate(servers):
        if s is not None:
            busy[k] = True
            tot = s.get('total')
            el = float(s.get('elapsed', 0.0))
            if tot is not None:
                rem = max(float(tot) - el, 0.0)
            else:
                rem = _residual_service(el, mu, sigma, rng)
            heapq.heappush(ev, (rem, 0, seq, 'dep', k)); seq += 1
    for t in ap:
        heapq.heappush(ev, (float(t), 1, seq, 'arr', 'P')); seq += 1
    for t in as_:
        heapq.heappush(ev, (float(t), 1, seq, 'arr', 'S')); seq += 1

    # queues by class, FIFO by arrival time (arrival order)
    qP = []
    qS = []
    for c in sorted(state.get('queue', []), key=lambda c: c['arr']):
        (qP if c['cls'] == 'P' else qS).append(float(c['arr']))
    qP_head = [0]
    qS_head = [0]

    waits = {'P': [], 'S': []}

    def start(k, t, arr, cls):
        busy[k] = True
        waits[cls].append(t - arr)
        d = next_service()
        nonlocal seq
        heapq.heappush(ev, (t + d, 0, seq, 'dep', k)); seq += 1

    def choose(t):
        nS = len(qS) - qS_head[0]
        nP = len(qP) - qP_head[0]
        if nS == 0 and nP == 0:
            return None
        if nS > 0:
            thr = max(tmin, theta - slope * nS)
            if t - qS[qS_head[0]] >= thr:
                a = qS[qS_head[0]]; qS_head[0] += 1
                return a, 'S'
        if nP > 0:
            a = qP[qP_head[0]]; qP_head[0] += 1
            return a, 'P'
        a = qS[qS_head[0]]; qS_head[0] += 1
        return a, 'S'

    # initial dispatch for idle agents if anyone is waiting
    for k in range(nsrv):
        if not busy[k]:
            c = choose(0.0)
            if c is None:
                break
            start(k, 0.0, c[0], c[1])

    while ev:
        t, _, _, kind, x = heapq.heappop(ev)
        if t >= T:
            break
        if kind == 'arr':
            (qP if x == 'P' else qS).append(t)
            # an arriving customer can only find a free agent if the queue was empty
            for k in range(nsrv):
                if not busy[k]:
                    c = choose(t)
                    if c is not None:
                        start(k, t, c[0], c[1])
                    break
        else:  # departure of agent x
            busy[x] = False
            c = choose(t)
            if c is not None:
                start(x, t, c[0], c[1])

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
