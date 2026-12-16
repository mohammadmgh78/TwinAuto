"""Discrete-event simulation of the help desk (System description, *Logic*).

Agent representation: servers[k] for agent k+1 is None when the agent is free
on the phones (Agents 1 and 2) or in the back office (Agent 3). Agent 3 is never
free while on the phones, so None for Agent 3 always means back office.
"""

import json
import math
import os

from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

_NAN = float('nan')
_INF = float('inf')


# ---------------------------------------------------------------- input models

def _draw_service(rng, mu, sigma):
    """Full service requirement of a new call: lognormal(mu, sigma)."""
    return float(rng.lognormal(mean=mu, sigma=sigma))


def _draw_remaining(rng, mu, sigma, e):
    """Remaining service time of a call with elapsed service e, where the
    requirement X ~ lognormal(mu, sigma) is conditioned on X > e.

    With Z = ln X ~ N(mu, sigma) and Y = (Z - mu) / sigma, the conditioning is
    Y > a with a = (ln e - mu) / sigma. Conditionally, the survival function
    of Y is uniform on (0, sf(a)]: sf(Y) = sf(a) * U with U ~ Uniform(0, 1].
    This is the same distribution as P(X <= x | X > e) = (F(x)-F(e))/(1-F(e)),
    computed in the upper tail to avoid cancellation.
    """
    if e <= 0.0:
        return _draw_service(rng, mu, sigma)
    a = (math.log(e) - mu) / sigma
    tail = float(norm.sf(a))
    u = 1.0 - rng.random()  # in (0, 1]
    if tail > 0.0:
        y = float(norm.isf(tail * u))
    else:
        # extreme tail (e far beyond the bulk): exponential approximation in y
        y = a - math.log(u) / a
    x = math.exp(mu + sigma * y)
    return max(x - e, 0.0)


def _fixed_arrivals(times, t_start):
    """Arrivals of the whole period from the fixed list, skipping those before
    t_start. Ids are positions in time order."""
    ordered = sorted(float(t) for t in times)
    for cid, t in enumerate(ordered):
        if t >= t_start:
            yield t, cid


def _poisson_arrivals(rng, lam, t_start, t_stop):
    """Homogeneous Poisson arrivals with rate lam (per minute) from t_start.
    Ids 0, 1, 2, ... in order of time. Only arrivals before t_stop are drawn."""
    if lam <= 0.0:
        return
    t = t_start
    cid = 0
    while True:
        t += float(rng.exponential(1.0 / lam))
        if t >= t_stop:
            return
        yield t, cid
        cid += 1


# ----------------------------------------------------------------- simulation

class _Sim:
    def __init__(self, mu, sigma, rng, svc_fixed, record):
        self.mu = mu
        self.sigma = sigma
        self.rng = rng
        self.svc_fixed = svc_fixed  # {agent_index(0..2): list} or None
        self.svc_ptr = [0, 0, 0]
        self.record = record
        self.queue = []           # list of dicts {'id', 'arr'}, FCFS
        self.servers = [None, None, None]
        self.events = []
        self.starts = []          # (time, agent, wait) for every start in window
        self.area = 0.0           # integral of queue length
        self.last = 0.0

    # service requirement for a call starting with agent index k
    def _service_for(self, k):
        if self.svc_fixed is not None:
            lst = self.svc_fixed[k]
            if self.svc_ptr[k] < len(lst):
                v = float(lst[self.svc_ptr[k]])
                self.svc_ptr[k] += 1
                return v
        return _draw_service(self.rng, self.mu, self.sigma)

    def _integrate(self, t):
        self.area += len(self.queue) * (t - self.last)
        self.last = t

    def _begin(self, k, cid, arr, t):
        """Agent k+1 starts serving call cid (arrived at arr) at time t."""
        total = self._service_for(k)
        self.servers[k] = {'id': cid, 'arr': arr, 'start': t,
                           'total': total, 'end': t + total}
        agent = k + 1
        self.starts.append((t, agent, t - arr))
        if self.record:
            self.events.append((t, 'start', cid, agent))

    def arrive(self, cid, t):
        """Rule 1 (arrival)."""
        self._integrate(t)
        if self.record:
            self.events.append((t, 'arrive', cid, None))
        # 1(a): lowest-numbered free agent on the phones (Agents 1, 2; Agent 3
        # is never free on the phones).
        if self.servers[0] is None:
            self._begin(0, cid, t, t)
            return
        if self.servers[1] is None:
            self._begin(1, cid, t, t)
            return
        # 1(b): join the end of the queue.
        self.queue.append({'id': cid, 'arr': t})
        if len(self.queue) >= 4 and self.servers[2] is None:
            head = self.queue.pop(0)
            self._begin(2, head['id'], head['arr'], t)

    def complete(self, k, t):
        """Rule 2 (completion) of the agent with index k at time t."""
        self._integrate(t)
        srv = self.servers[k]
        self.servers[k] = None
        if self.record:
            self.events.append((t, 'depart', srv['id'], k + 1))
        # 2(a) Agents 1, 2 and 2(b) Agent 3: take the head if anyone is waiting.
        # Otherwise the agent becomes free (Agents 1, 2) or returns to the back
        # office (Agent 3); both are represented by None.
        if self.queue:
            head = self.queue.pop(0)
            self._begin(k, head['id'], head['arr'], t)

    def run(self, arrivals, t_start, t_stop):
        """Process every event at t with t_start <= t < t_stop."""
        nxt = next(arrivals, None)
        while True:
            # earliest completion, ties broken by agent number (lowest first)
            comp_k, comp_t = None, _INF
            for k in range(3):
                s = self.servers[k]
                if s is not None and s['end'] < t_stop and s['end'] < comp_t:
                    comp_k, comp_t = k, s['end']
            arr_ok = nxt is not None and nxt[0] < t_stop
            if comp_k is not None and (not arr_ok or comp_t <= nxt[0]):
                # rule 5: completions before arrivals at the same instant
                self.complete(comp_k, comp_t)
            elif arr_ok:
                self.arrive(nxt[1], nxt[0])
                nxt = next(arrivals, None)
            else:
                break


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['service']['mu'])
    sigma = float(params['service']['sigma'])
    lam = float(params['arrival_rates'][period])  # calls per minute
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    # ---- customer ids
    ids_in = state.get('ids') or {}
    queue_in = state.get('queue', []) or []
    q_ids = ids_in.get('queue')
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(queue_in))]
    s_ids = ids_in.get('servers')
    if s_ids is None:
        s_ids = [-100 - k for k in range(3)]  # Agent 1: -100, Agent 2: -101, Agent 3: -102

    sim = _Sim(mu, sigma, rng,
               None if fixed.get('service') is None else
               [list(map(float, fixed['service'].get(str(a), []) or [])) for a in (1, 2, 3)],
               record)

    # ---- state at t_start
    sim.last = t_start
    for i, c in enumerate(queue_in):
        sim.queue.append({'id': q_ids[i], 'arr': float(c['arr'])})
    servers_in = state.get('servers', [None, None, None])
    for k in range(3):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            total = e + _draw_remaining(rng, mu, sigma, e)  # drawn once, on rng
        else:
            total = float(total)
        start = t_start - e
        sim.servers[k] = {'id': s_ids[k], 'arr': float(s['arr']), 'start': start,
                          'total': total, 'end': start + total}

    # ---- arrivals
    if fixed.get('arrivals') is not None:
        arrivals = _fixed_arrivals(fixed['arrivals'], t_start)
    else:
        arrivals = _poisson_arrivals(rng, lam, t_start, t_stop)

    sim.run(arrivals, t_start, t_stop)
    sim._integrate(t_stop)

    # ---- outputs over [t_start, t_stop)
    waits = [w for (_, _, w) in sim.starts]
    n = len(waits)
    if n == 0:
        y1 = y2 = y3 = _NAN
    else:
        y1 = sum(waits) / n
        y2 = sum(1 for (_, a, _) in sim.starts if a == 3) / n
        y3 = sum(1 for w in waits if w > 2.0) / n
    span = t_stop - t_start
    y4 = sim.area / span if span > 0 else _NAN
    out = {'y': (float(y1), float(y2), float(y3), float(y4))}

    if record:
        out['events'] = sim.events
        q_out = [{'arr': c['arr']} for c in sim.queue]
        s_out = []
        s_ids_out = []
        for k in range(3):
            s = sim.servers[k]
            if s is None:
                s_out.append(None)
                s_ids_out.append(None)
            else:
                s_out.append({'arr': s['arr'], 'elapsed': t_stop - s['start'],
                              'total': s['total']})
                s_ids_out.append(s['id'])
        out['state'] = {
            'queue': q_out,
            'servers': s_out,
            'ids': {'queue': [c['id'] for c in sim.queue], 'servers': s_ids_out},
        }
    return out
