"""Discrete-event simulation of the help desk (System description, *Logic*).

Agent 3 has three states: 'back' (back office), 'avail' (on the phones and free,
until R + 10 where R is its last completion) and 'serving'. Agents 1 and 2 are
either free (servers[k] is None) or serving (servers[k] is a call dict).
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
AVAIL_MINUTES = 10.0  # rule 2(b): available time of Agent 3 after a completion


def _group(agent):
    """Service group of an agent: Agents 1 and 2 are group A, Agent 3 is group B."""
    return 'B' if agent == 3 else 'A'


# ---------------------------------------------------------------- input models

def _draw_service(rng, mu, sigma):
    """Full service requirement of a new call: lognormal(mu, sigma)."""
    return float(rng.lognormal(mean=mu, sigma=sigma))


def _draw_remaining(rng, mu, sigma, e):
    """Remaining service time X - e, where X ~ lognormal(mu, sigma) given X > e.

    With Y = (ln X - mu) / sigma ~ N(0, 1) and a = (ln e - mu) / sigma, the
    conditional law of Y given Y > a has survival function sf(y) = sf(a) * U with
    U ~ Uniform(0, 1]. This is P(X <= x | X > e) = (F(x) - F(e)) / (1 - F(e)),
    evaluated in the upper tail to avoid cancellation.
    """
    if e <= 0.0:
        return _draw_service(rng, mu, sigma)  # nothing is known yet: unconditional draw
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
    def __init__(self, par, rng, svc_fixed, record):
        self.par = par              # {'A': (mu, sigma), 'B': (mu, sigma)}
        self.rng = rng
        self.svc_fixed = svc_fixed  # [list for agent 1, 2, 3] or None
        self.svc_ptr = [0, 0, 0]
        self.record = record
        self.queue = []             # dicts {'id', 'arr'}, FCFS
        self.servers = [None, None, None]  # Agents 1, 2, 3: call dict when serving
        self.a3 = 'back'            # Agent 3 state: 'back' | 'avail' | 'serving'
        self.a3_until = None        # R + 10 while 'avail'
        self.events = []
        self.starts = []            # (time, agent, wait) for every start
        self.area = 0.0             # integral of queue length
        self.last = 0.0

    def _service_for(self, agent):
        k = agent - 1
        if self.svc_fixed is not None:
            lst = self.svc_fixed[k]
            if self.svc_ptr[k] < len(lst):
                v = float(lst[self.svc_ptr[k]])
                self.svc_ptr[k] += 1
                return v
        mu, sigma = self.par[_group(agent)]
        return _draw_service(self.rng, mu, sigma)

    def _integrate(self, t):
        self.area += len(self.queue) * (t - self.last)
        self.last = t

    def _begin(self, agent, cid, arr, t):
        """Agent starts serving call cid (arrived at arr) at time t."""
        total = self._service_for(agent)
        k = agent - 1
        self.servers[k] = {'id': cid, 'arr': arr, 'start': t,
                           'total': total, 'end': t + total}
        if agent == 3:
            self.a3 = 'serving'
            self.a3_until = None
        self.starts.append((t, agent, t - arr))
        if self.record:
            self.events.append((t, 'start', cid, agent))

    def arrive(self, cid, t):
        """Rule 1 (arrival)."""
        self._integrate(t)
        if self.record:
            self.events.append((t, 'arrive', cid, None))
        # 1(a): lowest-numbered free agent on the phones: Agent 1, Agent 2, then
        # an available Agent 3.
        if self.servers[0] is None:
            self._begin(1, cid, t, t)
            return
        if self.servers[1] is None:
            self._begin(2, cid, t, t)
            return
        if self.a3 == 'avail':
            self._begin(3, cid, t, t)
            return
        # 1(b): join the end of the queue.
        self.queue.append({'id': cid, 'arr': t})
        if len(self.queue) >= 4 and self.a3 == 'back':
            head = self.queue.pop(0)
            self._begin(3, head['id'], head['arr'], t)

    def complete(self, agent, t):
        """Rule 2 (completion) of the agent at time t."""
        self._integrate(t)
        k = agent - 1
        srv = self.servers[k]
        self.servers[k] = None
        if self.record:
            self.events.append((t, 'depart', srv['id'], agent))
        if self.queue:
            # 2(a) and 2(b): take the head at once.
            head = self.queue.pop(0)
            self._begin(agent, head['id'], head['arr'], t)
        elif agent == 3:
            # 2(b): nobody waiting; Agent 3 becomes available until R + 10.
            self.a3 = 'avail'
            self.a3_until = t + AVAIL_MINUTES
        # 2(a) with nobody waiting: Agent 1 or 2 becomes free (servers[k] is None).

    def expire(self, t):
        """Rule 5(b): an available Agent 3 is not taken within 10 minutes; it goes
        to the back office."""
        self._integrate(t)
        self.a3 = 'back'
        self.a3_until = None

    def run(self, arrivals, t_stop):
        """Process every event at t with t < t_stop, in the order of rule 5."""
        nxt = next(arrivals, None)
        while True:
            # (a) completions: earliest; ties by agent number (lowest first)
            comp_agent, comp_t = None, _INF
            for k in range(3):
                s = self.servers[k]
                if s is not None and s['end'] < t_stop and s['end'] < comp_t:
                    comp_agent, comp_t = k + 1, s['end']
            # (b) expiry of an available Agent 3
            exp_t = self.a3_until if (self.a3 == 'avail' and self.a3_until < t_stop) else _INF
            # (c) arrivals
            arr_t = nxt[0] if (nxt is not None and nxt[0] < t_stop) else _INF

            if comp_agent is not None and comp_t <= exp_t and comp_t <= arr_t:
                self.complete(comp_agent, comp_t)
            elif exp_t < _INF and exp_t <= arr_t:
                self.expire(exp_t)
            elif arr_t < _INF:
                self.arrive(nxt[1], arr_t)
                nxt = next(arrivals, None)
            else:
                break


def _agent3_at_start(state, t_start):
    """Rule 3: state of Agent 3 at the start of a window.
    Returns (mode, until) with mode 'serving' | 'avail' | 'back'."""
    if state.get('servers', [None, None, None])[2] is not None:
        return 'serving', None
    today = state.get('today') or {}
    agents = today.get('agents') or []
    last = None
    if len(agents) > 2 and agents[2] is not None:
        last = agents[2].get('last_completion')
    if last is not None and t_start < float(last) + AVAIL_MINUTES:
        return 'avail', float(last) + AVAIL_MINUTES
    return 'back', None


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    par = {g: (float(params['service'][g]['mu']), float(params['service'][g]['sigma']))
           for g in ('A', 'B')}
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
        s_ids = [-100, -101, -102]

    svc_fixed = None
    if fixed.get('service') is not None:
        svc_fixed = [list(map(float, fixed['service'].get(str(a), []) or [])) for a in (1, 2, 3)]

    sim = _Sim(par, rng, svc_fixed, record)
    sim.last = t_start

    # ---- state at t_start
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
            total = e + _draw_remaining(rng, *par[_group(k + 1)], e)  # drawn once, on rng
        else:
            total = float(total)
        start = t_start - e
        sim.servers[k] = {'id': s_ids[k], 'arr': float(s['arr']), 'start': start,
                          'total': total, 'end': start + total}

    # Agent 3 status at t_start (rule 3)
    sim.a3, sim.a3_until = _agent3_at_start(state, t_start)

    # ---- arrivals
    if fixed.get('arrivals') is not None:
        arrivals = _fixed_arrivals(fixed['arrivals'], t_start)
    else:
        arrivals = _poisson_arrivals(rng, lam, t_start, t_stop)

    sim.run(arrivals, t_stop)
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
        s_out, s_ids_out = [], []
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
            'queue': [{'arr': c['arr']} for c in sim.queue],
            'servers': s_out,
            'ids': {'queue': [c['id'] for c in sim.queue], 'servers': s_ids_out},
        }
    return out
