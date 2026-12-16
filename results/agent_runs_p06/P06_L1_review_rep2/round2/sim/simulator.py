"""Discrete-event simulator for the call-centre model (System description, *Logic*).

Entry point: simulate_period(state, period, fixed, rng, params=None,
                             t_start=0.0, t_stop=30.0, record=False)
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

PERIOD_LEN = 30.0
N_AGENTS = 3
THRESHOLD = 5.0  # rule 1 threshold
NS_WEIGHT = 0.5  # rule 1: weight on the number of waiting Standard customers


class _Cust:
    __slots__ = ('id', 'cls', 'arr', 'start', 'total', 'end')

    def __init__(self, cid, cls, arr):
        self.id = cid
        self.cls = cls
        self.arr = arr
        self.start = None
        self.total = None
        self.end = None


def _residual_total(e, mu, sigma, rng):
    """Full requirement X given that X > e (lognormal), one uniform draw.
    Returns X; the remaining requirement is X - e."""
    U = rng.random()
    if e > 0:
        F = norm.cdf((math.log(e) - mu) / sigma)
    else:
        F = 0.0
    return math.exp(mu + sigma * norm.ppf(F + (1.0 - F) * U))


def _poisson_times(rate, t0, t1, rng):
    """Homogeneous Poisson arrival times in [t0, t1); first gap measured from t0."""
    out = []
    if rate <= 0 or t1 <= t0:
        return out
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        out.append(t)
    return out


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['service']['mu'])
    sigma = float(params['service']['sigma'])
    rate = {k: float(params['arrival_rate'][k][period]) for k in ('P', 'S')}

    fixed = fixed or {}
    fix_arr = {'P': fixed.get('arrivals_premium'), 'S': fixed.get('arrivals_standard')}
    fix_svc = fixed.get('service')

    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---- service requirement draws -------------------------------------
    svc_pos = [0]

    def draw_service():
        if fix_svc is not None and svc_pos[0] < len(fix_svc):
            x = float(fix_svc[svc_pos[0]])
            svc_pos[0] += 1
            return x
        return math.exp(mu + sigma * rng.standard_normal())

    # ---- input state ---------------------------------------------------
    ids_in = state.get('ids') or {}
    q_ids = ids_in.get('queue')
    s_ids = ids_in.get('servers')

    queue = []
    for k, c in enumerate(state.get('queue') or []):
        cid = int(q_ids[k]) if q_ids is not None else -(k + 1)
        queue.append(_Cust(cid, c['cls'], float(c['arr'])))

    servers = [None] * N_AGENTS
    for i, s in enumerate(state['servers']):
        if s is None:
            continue
        cid = int(s_ids[i]) if (s_ids is not None and s_ids[i] is not None) else -(100 + i)
        e = float(s['elapsed'])
        cust = _Cust(cid, s['cls'], float(s['arr']))
        if s.get('total') is None:
            total = _residual_total(e, mu, sigma, rng)
        else:
            total = float(s['total'])
        rem = max(total - e, 0.0)  # clamp only guards against rounding
        cust.total = total
        cust.start = t_start - e
        cust.end = t_start + rem
        servers[i] = cust

    # ---- arrivals ------------------------------------------------------
    end_arr = min(t_stop, PERIOD_LEN)
    if fix_arr['P'] is not None and fix_arr['S'] is not None:
        # ids are positions among all arrivals of the period (P first on ties)
        allarr = []
        for typ, pri in (('P', 0), ('S', 1)):
            for k, t in enumerate(fix_arr[typ]):
                allarr.append((float(t), pri, k, typ))
        allarr.sort(key=lambda x: (x[0], x[1], x[2]))
        arrivals = []
        for pos, (t, _, _, typ) in enumerate(allarr):
            if t_start <= t < t_stop:
                arrivals.append(_Cust(pos, typ, t))
    else:
        # ids 0, 1, 2, ... in order of time from t_start
        pending = []
        for typ, pri in (('P', 0), ('S', 1)):
            if fix_arr[typ] is not None:
                times = [float(t) for t in fix_arr[typ] if t_start <= t < t_stop]
            else:
                times = _poisson_times(rate[typ], t_start, end_arr, rng)
            for k, t in enumerate(times):
                pending.append((t, pri, k, typ))
        pending.sort(key=lambda x: (x[0], x[1], x[2]))
        arrivals = [_Cust(pos, typ, t) for pos, (t, _, _, typ) in enumerate(pending)]

    # ---- event loop ----------------------------------------------------
    events = [] if record else None
    waits = {'P': [], 'S': []}
    ai = 0
    INF = float('inf')

    def start(cust, idx, t):
        cust.start = t
        cust.total = draw_service()
        cust.end = t + cust.total
        servers[idx] = cust
        waits[cust.cls].append(t - cust.arr)
        if events is not None:
            events.append((t, 'start', cust.id, idx + 1, cust.cls))

    def choose(t):
        """Index in queue of the customer to take, per the choosing rules."""
        s_idx = next((k for k, c in enumerate(queue) if c.cls == 'S'), None)
        if s_idx is not None:
            n_s = sum(1 for c in queue if c.cls == 'S')  # includes S*
            if (t - queue[s_idx].arr) + NS_WEIGHT * n_s >= THRESHOLD:
                return s_idx
        p_idx = next((k for k, c in enumerate(queue) if c.cls == 'P'), None)
        if p_idx is not None:
            return p_idx
        return s_idx

    def agent_free(idx, t):
        servers[idx] = None
        if queue:
            k = choose(t)
            cust = queue.pop(k)
            start(cust, idx, t)

    while True:
        t_comp = min((c.end for c in servers if c is not None), default=INF)
        t_arr = arrivals[ai].arr if ai < len(arrivals) else INF
        t = min(t_comp, t_arr)
        if t == INF or t >= t_stop:
            break

        # (a) service completions at t, in increasing agent number
        while True:
            idx = next((i for i in range(N_AGENTS)
                        if servers[i] is not None and servers[i].end == t), None)
            if idx is None:
                break
            cust = servers[idx]
            if events is not None:
                events.append((t, 'depart', cust.id, idx + 1, cust.cls))
            agent_free(idx, t)

        # (b) arrivals at t (Premium before Standard on ties, then by id)
        while ai < len(arrivals) and arrivals[ai].arr == t:
            cust = arrivals[ai]
            ai += 1
            if events is not None:
                events.append((t, 'arrive', cust.id, None, cust.cls))
            idle = next((i for i in range(N_AGENTS) if servers[i] is None), None)
            if idle is not None:
                start(cust, idle, t)
            else:
                queue.append(cust)

    def _mean(xs):
        return float(np.mean(xs)) if xs else float('nan')

    out = {'y': (_mean(waits['P']), _mean(waits['S']))}

    if record:
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c.arr, 'cls': c.cls} for c in queue],
            'servers': [
                None if c is None else
                {'arr': c.arr, 'cls': c.cls, 'elapsed': t_stop - c.start, 'total': c.total}
                for c in servers
            ],
            'ids': {
                'queue': [c.id for c in queue],
                'servers': [None if c is None else c.id for c in servers],
            },
        }
    return out
