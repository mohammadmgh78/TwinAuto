"""Discrete-event simulator of the two-server help desk.

Implements the Logic and Input models of the System description in CLAUDE.md:
  - one FIFO queue, capacity 8 in system (queue + both servers), arrivals balk at 8;
  - Server 1 checked on its completion and on every queue join (takes any waiting customer);
  - Server 2 checked on its completion and on every queue join (takes the front customer only if
    at least 3 are waiting);
  - non-preemptive service; same-instant order: completions (S1 then S2, each followed by its
    check), then arrivals one at a time (balk test, join, S1 check, S2 check);
  - Poisson arrivals with a rate per period; lognormal service shared by both servers;
  - in-service customers at window start: total given -> use it; total None -> draw from the
    lognormal conditioned on exceeding the elapsed service (inverse-CDF method).
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
OVERFLOW_THRESHOLD = 3   # Server 2 starts only if at least this many are waiting
INF = math.inf

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'params.json')
with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _unpack_params(params):
    p = _DEFAULT_PARAMS if params is None else params
    rates = np.asarray(p['arrival_rate'], dtype=float)
    return rates, float(p['mu']), float(p['sigma'])


def _draw_service(rng, mu, sigma):
    """Full service requirement from the lognormal."""
    return math.exp(mu + sigma * float(rng.standard_normal()))


def _draw_residual_total(elapsed, mu, sigma, rng):
    """Full requirement S from the lognormal conditioned on S > elapsed.

    U ~ Uniform(F(e), 1), S = F^{-1}(U), where F is the lognormal CDF.
    """
    if elapsed > 0:
        lo = float(ndtr((math.log(elapsed) - mu) / sigma))
    else:
        lo = 0.0
    u = rng.uniform(lo, 1.0)
    return math.exp(mu + sigma * float(ndtri(u)))


class _PeriodSim:
    def __init__(self, state, rng, rate, mu, sigma, fixed, t_start, t_stop, record):
        self.rng = rng
        self.rate = rate
        self.mu = mu
        self.sigma = sigma
        self.t0 = float(t_start)
        self.t1 = float(t_stop)
        self.record = record
        self.events = []

        fixed_svc = fixed.get('service')
        self.fixed_svc = None if fixed_svc is None else [float(x) for x in fixed_svc]
        self.svc_pos = 0

        self.dep_sum = 0.0
        self.dep_n = 0
        self.n_balk = 0
        self.busy2_time = 0.0
        self.busy2_since = None

        # ---- state at t_start -------------------------------------------
        qarr = [float(a) for a in state.get('queue', [])]
        ids = state.get('ids')
        servers_state = state['servers']
        if ids is None:
            qids = [-(i + 1) for i in range(len(qarr))]
            sids = [(-100 if servers_state[0] is not None else None),
                    (-101 if servers_state[1] is not None else None)]
        else:
            qids = list(ids['queue'])
            sids = list(ids['servers'])

        self.queue = deque((qids[i], qarr[i]) for i in range(len(qarr)))

        # srv[k] = dict(id, arr, begin, end, total); begin = virtual start of service
        self.srv = [None, None]
        for k in (0, 1):
            s = servers_state[k]
            if s is None:
                continue
            e = float(s['elapsed'])
            total = s.get('total')
            if total is None:
                total = _draw_residual_total(e, mu, sigma, rng)
            total = float(total)
            end = self.t0 + (total - e)
            self.srv[k] = {'id': sids[k], 'arr': float(s['arr']),
                           'begin': end - total, 'end': end, 'total': total}
        if self.srv[1] is not None:
            self.busy2_since = self.t0

        # ---- arrivals -----------------------------------------------------
        fixed_arr = fixed.get('arrivals')
        if fixed_arr is not None:
            self.fixed_arr = [float(a) for a in fixed_arr]
            self.arr_pos = 0
            while self.arr_pos < len(self.fixed_arr) and self.fixed_arr[self.arr_pos] < self.t0:
                self.arr_pos += 1  # already in state
            self.next_arr = self.fixed_arr[self.arr_pos] if self.arr_pos < len(self.fixed_arr) else INF
            self.next_arr_id = self.arr_pos
        else:
            self.fixed_arr = None
            self.next_arr = self.t0 + rng.exponential(1.0 / rate) if rate > 0 else INF
            self.next_arr_id = 0

    # ---- event helpers ---------------------------------------------------
    def _log(self, t, event, cid, server):
        if self.record:
            self.events.append((float(t), event, cid, server))

    def _advance_arrival(self):
        if self.fixed_arr is not None:
            self.arr_pos += 1
            if self.arr_pos < len(self.fixed_arr):
                self.next_arr = self.fixed_arr[self.arr_pos]
                self.next_arr_id = self.arr_pos
            else:
                self.next_arr = INF
        else:
            if self.rate > 0:
                self.next_arr = self.next_arr + self.rng.exponential(1.0 / self.rate)
            else:
                self.next_arr = INF
            self.next_arr_id += 1

    def _start(self, k, t):
        cid, arr = self.queue.popleft()
        if self.fixed_svc is not None and self.svc_pos < len(self.fixed_svc):
            total = self.fixed_svc[self.svc_pos]
            self.svc_pos += 1
        else:
            total = _draw_service(self.rng, self.mu, self.sigma)
        self.srv[k] = {'id': cid, 'arr': arr, 'begin': t, 'end': t + total, 'total': total}
        self._log(t, 'start', cid, k + 1)
        if k == 1:
            self.busy2_since = t

    def _check(self, k, t):
        if k == 0:
            # Server 1: any waiting customer
            if self.srv[0] is None and self.queue:
                self._start(0, t)
        else:
            # Server 2: only if at least OVERFLOW_THRESHOLD are waiting
            if self.srv[1] is None and len(self.queue) >= OVERFLOW_THRESHOLD:
                self._start(1, t)

    def _complete(self, k, t):
        s = self.srv[k]
        self.srv[k] = None
        self._log(t, 'depart', s['id'], k + 1)
        self.dep_sum += t - s['arr']
        self.dep_n += 1
        if k == 1:
            self.busy2_time += t - self.busy2_since
            self.busy2_since = None
        self._check(k, t)

    def _arrive(self, t):
        cid = self.next_arr_id
        self._advance_arrival()
        n_in = len(self.queue) + (self.srv[0] is not None) + (self.srv[1] is not None)
        if n_in >= CAPACITY:
            self._log(t, 'balk', cid, None)
            self.n_balk += 1
        else:
            self._log(t, 'arrive', cid, None)
            self.queue.append((cid, t))
            self._check(0, t)
            self._check(1, t)

    # ---- main loop -------------------------------------------------------
    def run(self):
        while True:
            c0 = self.srv[0]['end'] if self.srv[0] is not None else INF
            c1 = self.srv[1]['end'] if self.srv[1] is not None else INF
            ta = self.next_arr
            tmin = min(c0, c1, ta)
            if tmin == INF or tmin >= self.t1:
                break
            if c0 == tmin:
                self._complete(0, tmin)
            elif c1 == tmin:
                self._complete(1, tmin)
            else:
                self._arrive(tmin)

        if self.srv[1] is not None:
            self.busy2_time += self.t1 - self.busy2_since
            self.busy2_since = self.t1  # avoid double counting if called again

        window = self.t1 - self.t0
        y1 = self.dep_sum / self.dep_n if self.dep_n > 0 else math.nan
        y2 = self.busy2_time / window if window > 0 else math.nan
        out = {'y': (y1, y2), 'n_balk': int(self.n_balk)}
        if self.record:
            out['events'] = self.events
            out['state'] = self._final_state()
        return out

    def _final_state(self):
        queue = [arr for _, arr in self.queue]
        servers = []
        for s in self.srv:
            if s is None:
                servers.append(None)
            else:
                servers.append({'arr': s['arr'],
                                'elapsed': self.t1 - s['begin'],
                                'total': s['total']})
        ids = {'queue': [cid for cid, _ in self.queue],
               'servers': [None if s is None else s['id'] for s in self.srv]}
        return {'queue': queue, 'servers': servers, 'ids': ids}


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.

    state: {'queue': [arr, ...], 'servers': [s1, s2], 'ids': optional}, times relative to period start.
    fixed: {'arrivals': list or None, 'service': list or None}.
    rng: numpy.random.Generator, used for all randomness.
    """
    rates, mu, sigma = _unpack_params(params)
    period = int(period)
    if not 0 <= period < len(rates):
        raise ValueError(f'period must be in 0..{len(rates) - 1}, got {period}')
    fixed = fixed or {}
    sim = _PeriodSim(state, rng, float(rates[period]), mu, sigma, fixed,
                     t_start, t_stop, record)
    return sim.run()
