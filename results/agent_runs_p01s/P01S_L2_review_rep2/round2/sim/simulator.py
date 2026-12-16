"""Discrete-event simulator of the two-server help desk.

Implements the System description in CLAUDE.md. Parameters come from
sim.fit.fit() (sim/params.json by default). All randomness is drawn from the
rng argument. Times are minutes from the start of the simulated period.
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8        # customers in the system (queue + both servers) at most
S2_THRESHOLD = 3    # Server 2 starts only if at least this many are waiting
PERIOD_LEN = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


class _Cust:
    __slots__ = ('id', 'arr', 'start', 'total', 'end')

    def __init__(self, cid, arr):
        self.id = cid
        self.arr = arr        # arrival time (relative to period start)
        self.start = None     # service start time (relative)
        self.total = None     # full service requirement
        self.end = None       # departure time = start + total


class _PeriodSim:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop, record):
        self.mu = float(params['service_log_mean'])
        self.sigma = float(params['service_log_sd'])
        self.rate = float(params['arrival_rate'][int(period)])
        self.rng = rng
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)
        self.record = record
        self.events = []
        self.n_balk = 0
        self.dep_sojourns = []
        self.s2_customers = []

        self.svc_list = fixed.get('service')
        self.svc_pos = 0

        # ----- initial state, taken as it is at t_start -----
        self.queue = deque()
        self.servers = [None, None]
        ids = state.get('ids') or {}
        q_ids = ids.get('queue')
        s_ids = ids.get('servers')
        for i, a in enumerate(state['queue']):
            cid = q_ids[i] if q_ids is not None else -(i + 1)
            self.queue.append(_Cust(cid, float(a)))
        for k in (0, 1):
            sv = state['servers'][k]
            if sv is None:
                continue
            cid = s_ids[k] if s_ids is not None else -100 - k
            c = _Cust(cid, float(sv['arr']))
            e = float(sv['elapsed'])
            c.start = self.t_start - e
            if sv.get('total') is not None:
                c.total = float(sv['total'])
            else:
                c.total = self._draw_conditional(e)
            c.end = c.start + c.total
            self.servers[k] = c
            if k == 1:
                self.s2_customers.append(c)

        # ----- arrival schedule over [t_start, t_stop) -----
        if fixed.get('arrivals') is not None:
            times = [float(a) for a in fixed['arrivals']]
            self.arrivals = sorted(
                (a, i) for i, a in enumerate(times) if self.t_start <= a < self.t_stop)
        else:
            arr = []
            if self.rate > 0.0:
                t = self.t_start
                n = 0
                while True:
                    t += rng.exponential(1.0 / self.rate)
                    if t >= self.t_stop:
                        break
                    arr.append((t, n))
                    n += 1
            self.arrivals = arr
        self.ai = 0

    # ----- random draws -----
    def _draw_service(self):
        """Service requirement for a service that starts now."""
        if self.svc_list is not None and self.svc_pos < len(self.svc_list):
            r = float(self.svc_list[self.svc_pos])
            self.svc_pos += 1
            return r
        return math.exp(self.mu + self.sigma * float(self.rng.standard_normal()))

    def _draw_conditional(self, e):
        """Total T of a lognormal conditioned on T > e, drawn by inversion."""
        F = float(ndtr((math.log(e) - self.mu) / self.sigma)) if e > 0.0 else 0.0
        u = float(self.rng.uniform(F, 1.0))
        u = min(u, float(np.nextafter(1.0, 0.0)))
        if u <= 0.0:
            u = float(np.finfo(float).tiny)
        return math.exp(self.mu + self.sigma * float(ndtri(u)))

    # ----- server rules -----
    def _start(self, c, k, t):
        c.start = t
        c.total = self._draw_service()
        c.end = t + c.total
        self.servers[k] = c
        if k == 1:
            self.s2_customers.append(c)
        if self.record:
            self.events.append((t, 'start', c.id, k + 1))

    def _apply_s1(self, t):
        """Server 1 rule: idle and queue not empty -> take the front customer."""
        if self.servers[0] is None and self.queue:
            self._start(self.queue.popleft(), 0, t)

    def _s2_test(self, t):
        """Server 2 test: idle and at least 3 waiting -> take the front customer
        (the same one Server 1 would take next)."""
        if self.servers[1] is None and len(self.queue) >= S2_THRESHOLD:
            self._start(self.queue.popleft(), 1, t)

    # ----- event handlers -----
    def _depart(self, k, t):
        c = self.servers[k]
        self.servers[k] = None
        self.dep_sojourns.append(t - c.arr)
        if self.record:
            self.events.append((t, 'depart', c.id, k + 1))
        self._apply_s1(t)
        if k == 1:                      # case (a): Server 2 became free
            self._s2_test(t)

    def _arrive(self, cid, t):
        busy = sum(1 for s in self.servers if s is not None)
        if len(self.queue) + busy >= CAPACITY:
            self.n_balk += 1
            if self.record:
                self.events.append((t, 'balk', cid, None))
            self._apply_s1(t)           # Server 1 rule after every arrival
            return
        if self.record:
            self.events.append((t, 'arrive', cid, None))
        self.queue.append(_Cust(cid, t))
        self._apply_s1(t)
        self._s2_test(t)                # case (b): a customer joined the queue

    # ----- main loop -----
    def run(self):
        n_arr = len(self.arrivals)
        while True:
            dep = None                  # (time, server index); Server 1 wins ties
            for k in (0, 1):
                c = self.servers[k]
                if c is not None and (dep is None or c.end < dep[0]):
                    dep = (c.end, k)
            arr_t = self.arrivals[self.ai][0] if self.ai < n_arr else None

            if dep is not None and (arr_t is None or dep[0] <= arr_t):
                # departures are processed before arrivals at the same instant
                if dep[0] >= self.t_stop:
                    break
                self._depart(dep[1], dep[0])
            elif arr_t is not None:
                if arr_t >= self.t_stop:
                    break
                t, cid = self.arrivals[self.ai]
                self.ai += 1
                self._arrive(cid, t)
            else:
                break

    def result(self):
        t0, t1 = self.t_start, self.t_stop
        length = t1 - t0
        y1 = float(np.mean(self.dep_sojourns)) if self.dep_sojourns else float('nan')
        busy2 = 0.0
        for c in self.s2_customers:
            lo = max(c.start, t0)
            hi = min(c.end, t1)
            if hi > lo:
                busy2 += hi - lo
        y2 = busy2 / length if length > 0 else float('nan')
        out = {'y': (y1, y2), 'n_balk': int(self.n_balk)}
        if self.record:
            out['events'] = self.events
            out['state'] = {
                'queue': [c.arr for c in self.queue],
                'servers': [None if c is None else
                            {'arr': c.arr, 'elapsed': t1 - c.start, 'total': c.total}
                            for c in self.servers],
                'ids': {'queue': [c.id for c in self.queue],
                        'servers': [None if c is None else c.id for c in self.servers]},
            }
        return out


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    sim = _PeriodSim(state, period, fixed or {}, rng, params, t_start, t_stop, record)
    sim.run()
    return sim.result()
