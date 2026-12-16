"""Discrete-event simulator of the help desk, built from the System description.

Entry point: simulate_period(state, period, fixed, rng, params=None, t_start=0.0,
t_stop=30.0, record=False).
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8            # customers in queue + in service at most
S2_THRESHOLD = 5        # Server 2 starts only if n >= 5 waiting customers
PERIOD_MINUTES = 30.0

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _lognorm_cdf(x, mu, sigma):
    if x <= 0.0:
        return 0.0
    return float(ndtr((math.log(x) - mu) / sigma))


def _lognorm_ppf(u, mu, sigma):
    return math.exp(mu + sigma * float(ndtri(u)))


def _total_given_elapsed(rng, e, mu, sigma):
    """Draw T from the lognormal conditioned on T > e (inverse-CDF method)."""
    F = _lognorm_cdf(e, mu, sigma)
    u = rng.uniform(F, 1.0)          # u in [F(e), 1)
    if u <= 0.0:                     # guard against ppf(0) = -inf
        u = np.nextafter(0.0, 1.0)
    T = _lognorm_ppf(u, mu, sigma)
    return max(T, e)


class _Desk:
    def __init__(self, t_start, t_stop, mu, sigma, fixed_service, rng, record):
        self.t_start = t_start
        self.t_stop = t_stop
        self.mu = mu
        self.sigma = sigma
        self.fixed_service = fixed_service   # list or None
        self.fixed_idx = 0
        self.rng = rng
        self.record = record
        self.events = []
        self.queue = deque()                 # dicts: {'arr', 'id'}
        self.servers = [None, None]          # dicts: {'arr','id','total','depart'}
        self.busy2 = 0.0
        self.busy2_since = None
        self.y1_sum = 0.0
        self.y1_n = 0
        self.n_balk = 0

    def log(self, t, ev, cid, srv):
        if self.record:
            self.events.append((float(t), ev, cid, srv))

    def draw_requirement(self):
        if self.fixed_service is not None and self.fixed_idx < len(self.fixed_service):
            T = float(self.fixed_service[self.fixed_idx])
            self.fixed_idx += 1
            return T
        return float(self.rng.lognormal(self.mu, self.sigma))

    def start(self, k, t):
        c = self.queue.popleft()
        T = self.draw_requirement()
        self.servers[k] = {'arr': c['arr'], 'id': c['id'], 'total': T, 'depart': t + T}
        self.log(t, 'start', c['id'], k + 1)
        if k == 1:
            self.busy2_since = t

    def dispatch(self, t):
        # Server 1 rule: idle and n >= 1 -> start front of queue.
        if self.servers[0] is None and len(self.queue) >= 1:
            self.start(0, t)
        # Server 2 rule: idle and n >= 5 -> start front of queue (n recounted).
        if self.servers[1] is None and len(self.queue) >= S2_THRESHOLD:
            self.start(1, t)

    def depart(self, k, t):
        s = self.servers[k]
        self.servers[k] = None
        if self.t_start <= t < self.t_stop:
            self.y1_sum += t - s['arr']
            self.y1_n += 1
        self.log(t, 'depart', s['id'], k + 1)
        if k == 1:
            self.busy2 += t - self.busy2_since
            self.busy2_since = None
        self.dispatch(t)

    def arrive(self, t, cid):
        in_system = len(self.queue) + sum(1 for s in self.servers if s is not None)
        if in_system >= CAPACITY:
            self.n_balk += 1
            self.log(t, 'balk', cid, None)
        else:
            self.log(t, 'arrive', cid, None)
            self.queue.append({'arr': t, 'id': cid})
            self.dispatch(t)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False):
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["service_lognormal"]["mu"])
    sigma = float(p["service_lognormal"]["sigma"])
    rate = float(p["arrival_rate_per_min"][period])

    t_start = float(t_start)
    t_stop = float(t_stop)
    if not (0.0 <= t_start <= t_stop <= PERIOD_MINUTES):
        raise ValueError("need 0 <= t_start <= t_stop <= 30")

    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_svc = fixed.get("service")

    # ---- arrivals in [t_start, t_stop), as (time, id), in time order ----
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if t_start <= float(a) < t_stop]
        arrivals.sort(key=lambda x: (x[0], x[1]))
    else:
        arrivals = []
        if rate > 0.0:
            t = t_start
            k = 0
            while True:
                t += float(rng.exponential(1.0 / rate))
                if t >= t_stop:
                    break
                arrivals.append((t, k))
                k += 1

    desk = _Desk(t_start, t_stop, mu, sigma, fixed_svc, rng, record)

    # ---- initial state ----
    q_in = state.get("queue", []) or []
    ids = state.get("ids")
    if ids is None:
        q_ids = [-(i + 1) for i in range(len(q_in))]
        srv_ids = [-100, -101]
    else:
        q_ids = list(ids["queue"])
        srv_ids = list(ids["servers"])
    for a, cid in zip(q_in, q_ids):
        desk.queue.append({'arr': float(a), 'id': cid})

    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _total_given_elapsed(rng, e, mu, sigma)
        else:
            total = float(total)
        rem = max(0.0, total - e)
        desk.servers[k] = {'arr': float(s["arr"]), 'id': srv_ids[k],
                           'total': total, 't_rem': rem, 'depart': t_start + rem}
    if desk.servers[1] is not None:
        desk.busy2_since = t_start

    # Departures due at t_start first (Server 1 before Server 2), then dispatch.
    for k in (0, 1):
        s = desk.servers[k]
        if s is not None and s['depart'] <= t_start:
            desk.depart(k, t_start)
    desk.dispatch(t_start)

    # ---- main event loop ----
    ai = 0
    while True:
        t_dep, k_dep = math.inf, None
        for k in (0, 1):
            s = desk.servers[k]
            if s is not None and s['depart'] < t_dep:
                t_dep, k_dep = s['depart'], k
        t_arr = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t_next = min(t_dep, t_arr)
        if t_next >= t_stop:
            break
        if t_dep <= t_arr:
            desk.depart(k_dep, t_dep)
        else:
            _, cid = arrivals[ai]
            ai += 1
            desk.arrive(t_arr, cid)

    # ---- outputs over [t_start, t_stop) ----
    window = t_stop - t_start
    if desk.servers[1] is not None:
        desk.busy2 += t_stop - desk.busy2_since
    y1 = desk.y1_sum / desk.y1_n if desk.y1_n > 0 else float("nan")
    y2 = desk.busy2 / window if window > 0 else float("nan")
    result = {'y': (y1, y2), 'n_balk': int(desk.n_balk)}

    if record:
        srv_out = []
        srv_ids_out = []
        for s in desk.servers:
            if s is None:
                srv_out.append(None)
                srv_ids_out.append(None)
            else:
                elapsed = s['total'] - (s['depart'] - t_stop)
                srv_out.append({'arr': s['arr'], 'elapsed': elapsed, 'total': s['total']})
                srv_ids_out.append(s['id'])
        result['events'] = desk.events
        result['state'] = {
            'queue': [c['arr'] for c in desk.queue],
            'servers': srv_out,
            'ids': {'queue': [c['id'] for c in desk.queue], 'servers': srv_ids_out},
        }
    return result
