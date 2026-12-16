"""Discrete-event simulation of the help desk (System description, *Logic*).

Events: 'arrive', 'depart' (scheduled), and 'start' (immediate consequence of an
arrive/depart event or of the starting condition at t_start).
"""
import heapq
import itertools
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

TOL = 1e-6
WAIT_THRESHOLD = 2.0  # minutes, for y3
WINDOW_MINUTES = 10.0  # Agent 3 stays on the phones this long after each call it serves

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
_DEFAULT_PARAMS = None
if os.path.exists(_PARAMS_PATH):
    with open(_PARAMS_PATH, encoding='utf-8') as _f:
        _DEFAULT_PARAMS = json.load(_f)

_NAN = float('nan')
_RANK_DEPART = 0  # all departs before arrivals at the same time
_RANK_ARRIVE = 1


def _draw_total_given_elapsed(elapsed, mu, sigma, rng):
    """Draw a lognormal service T conditioned on T > elapsed (inverse CDF)."""
    if elapsed > 0:
        f0 = float(norm.cdf((math.log(elapsed) - mu) / sigma))
    else:
        f0 = 0.0
    u = f0 + (1.0 - f0) * float(rng.random())
    u = min(u, 1.0 - 1e-12)
    return float(math.exp(mu + sigma * float(norm.ppf(u))))


class _Run:
    def __init__(self, state, lam, mu, sigma, fixed, rng, t_start, t_stop):
        self.lam = lam
        self.mu = mu
        self.sigma = sigma
        self.rng = rng
        self.t_start = t_start
        self.t_stop = t_stop
        self.next_id_in = int(state['next_id'])

        self.fixed_svc = None
        if fixed.get('service') is not None:
            self.fixed_svc = {int(k): list(v) for k, v in fixed['service'].items()}
        self.svc_ptr = {1: 0, 2: 0, 3: 0}

        self.queue = deque()
        self.servers = {1: None, 2: None, 3: None}
        self.heap = []
        self.seq = itertools.count()
        self.area = 0.0
        self.last = t_start

        self.events = []
        self.starts = []             # (t, server, id, wait) for starts in window
        self.svc_inputs = {1: [], 2: [], 3: []}
        self.arrivals_processed = []  # {'t', 'id'}

        # Queue: FIFO by joining time (list order carries no rule).
        for c in sorted(state['queue'], key=lambda c: (float(c['q']), c['id'])):
            self.queue.append({'id': c['id'], 'arr': float(c['arr']), 'q': float(c['q'])})

        # End of Agent 3's most recent call, on the period-relative scale of the period
        # being simulated (the same scale as t). It is never converted to another scale
        # and never reset by a period start or by t_start.
        # If Agent 3 is free at t_start, it is the latest server-3 entry of
        # today['completions'] (oldest first, so the last one with server 3), used as
        # given; those times may be negative (earlier periods). None if there is no such
        # entry today, i.e. not inside a window. If busy, the window starts when the
        # current call ends (set in run() at that depart).
        self.last3_end = None
        if state['servers'][2] is None:
            comps = (state.get('today') or {}).get('completions') or []
            for entry in comps:
                if int(entry[1]) == 3:
                    self.last3_end = float(entry[0])

        # Callers in service at t_start.
        for s in (1, 2, 3):
            c = state['servers'][s - 1]
            if c is None:
                continue
            elapsed = float(c['elapsed'])
            total = c.get('total')
            if total is None:
                total = _draw_total_given_elapsed(elapsed, mu, sigma, rng)
            total = float(total)
            self.servers[s] = {
                'id': c['id'], 'arr': float(c['arr']), 'q': float(c['q']),
                'total': total, 'svc_start': t_start - elapsed,
            }
            remaining = max(total - elapsed, 0.0)
            heapq.heappush(self.heap, (t_start + remaining, _RANK_DEPART, s,
                                       next(self.seq), 'depart', s))

        # Arrivals in the window.
        if fixed.get('arrivals') is not None:
            arr = []
            for a in fixed['arrivals']:
                t = float(a['t'])
                if t < t_start - TOL or t >= t_stop - TOL:
                    continue
                arr.append((t, int(a['id'])))
            arr.sort()
        else:
            arr = []
            t = t_start
            n = self.next_id_in
            while True:
                t = t + float(rng.exponential(1.0 / lam))
                if t >= t_stop - TOL:
                    break
                n += 1
                arr.append((t, n))
        for t, cid in arr:
            heapq.heappush(self.heap, (t, _RANK_ARRIVE, cid, next(self.seq), 'arrive', (t, cid)))

    # ----- helpers -----
    def draw_service(self, s):
        if self.fixed_svc is not None:
            lst = self.fixed_svc.get(s, [])
            if self.svc_ptr[s] < len(lst):
                v = float(lst[self.svc_ptr[s]])
                self.svc_ptr[s] += 1
                return v
        return float(self.rng.lognormal(self.mu, self.sigma))

    def log(self, t, event, cid, server):
        self.events.append((t, event, cid, server))

    def advance(self, t):
        """Accumulate the integral of the number waiting up to time t."""
        if t > self.last:
            self.area += len(self.queue) * (t - self.last)
            self.last = t

    def start(self, s, t):
        c = self.queue.popleft()
        wait = t - c['q']
        # Queue-joining times are never reset when other callers start service.
        svc = self.draw_service(s)
        self.servers[s] = {'id': c['id'], 'arr': c['arr'], 'q': c['q'],
                           'total': svc, 'svc_start': t}
        self.starts.append((t, s, c['id'], wait))
        self.svc_inputs[s].append(svc)
        heapq.heappush(self.heap, (t + svc, _RANK_DEPART, s, next(self.seq), 'depart', s))
        self.log(t, 'start', c['id'], s)

    def inside_window(self, t):
        """Agent 3 is inside its 10-minute window at time t: free, and strictly less
        than 10 minutes after the end of its most recent call."""
        return (self.servers[3] is None and self.last3_end is not None
                and t < self.last3_end + WINDOW_MINUTES - TOL)

    def dispatch(self, t, arrival_on_empty=False):
        """arrival_on_empty: the event being processed is an arrival that found the
        queue empty (clause (b) of dispatch step 3)."""
        changed = True
        while changed:
            changed = False
            if self.servers[1] is None and self.queue:
                self.start(1, t)
                changed = True
            if self.servers[2] is None and self.queue:
                self.start(2, t)
                changed = True
            if self.servers[3] is None and (
                    len(self.queue) >= 4
                    or (arrival_on_empty and len(self.queue) >= 1
                        and self.inside_window(t))):
                self.start(3, t)
                changed = True

    # ----- main loop -----
    def run(self):
        self.dispatch(self.t_start)  # starting condition at t_start
        while self.heap and self.heap[0][0] < self.t_stop - TOL:
            t, _rank, _key, _seq, kind, payload = heapq.heappop(self.heap)
            self.advance(t)
            if kind == 'depart':
                s = payload
                c = self.servers[s]
                self.servers[s] = None
                self.log(t, 'depart', c['id'], s)
                if s == 3:
                    self.last3_end = t  # end of Agent 3's most recent call
                    if self.queue:
                        # Agent 3 stays on the phones and starts the head of the queue.
                        self.start(3, t)
                    # if queue is empty, Agent 3 is free and inside its 10-minute window
                self.dispatch(t)
            else:
                cid = payload[1]
                found_empty = not self.queue
                self.queue.append({'id': cid, 'arr': t, 'q': t})
                self.arrivals_processed.append({'t': t, 'id': cid})
                self.log(t, 'arrive', cid, None)
                self.dispatch(t, arrival_on_empty=found_empty)
        self.advance(self.t_stop)

    def outputs(self):
        n = len(self.starts)
        if n == 0:
            y1 = _NAN
            y2 = _NAN
            y3 = _NAN
        else:
            waits = [w for (_, _, _, w) in self.starts]
            y1 = sum(waits) / n
            y2 = sum(1 for (_, s, _, _) in self.starts if s == 3) / n
            y3 = sum(1 for w in waits if w > WAIT_THRESHOLD + TOL) / n
        window = self.t_stop - self.t_start
        y4 = self.area / window if window > 0 else _NAN
        return (float(y1), float(y2), float(y3), float(y4))

    def out_state(self):
        next_id = self.next_id_in
        for a in self.arrivals_processed:
            next_id = max(next_id, a['id'])
        queue = [{'id': c['id'], 'arr': c['arr'], 'q': c['q']} for c in self.queue]
        servers = []
        for s in (1, 2, 3):
            c = self.servers[s]
            if c is None:
                servers.append(None)
            else:
                servers.append({'id': c['id'], 'arr': c['arr'], 'q': c['q'],
                                'elapsed': self.t_stop - c['svc_start'],
                                'total': c['total']})
        return {'next_id': next_id, 'queue': queue, 'servers': servers}


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise ValueError('no params given and sim/params.json not found')
    fixed = fixed or {}
    lam = float(params['arrival_rates'][int(period)])
    run = _Run(state, lam, float(params['service_mu']),
               float(params['service_sigma']), fixed, rng,
               float(t_start), float(t_stop))
    run.run()

    out = {'y': run.outputs()}
    if record:
        out['events'] = run.events
        out['state'] = run.out_state()
        out['inputs'] = {
            'arrivals': run.arrivals_processed,
            'service': {str(s): run.svc_inputs[s] for s in (1, 2, 3)},
        }
    return out
