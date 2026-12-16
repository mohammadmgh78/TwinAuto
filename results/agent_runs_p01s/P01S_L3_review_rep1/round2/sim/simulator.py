"""Discrete-event simulator of the help desk (System description in CLAUDE.md).

All times are minutes from the period start, as in the data.
"""
import json
import math
import os

from scipy.stats import norm

PERIOD_LENGTH = 30.0   # minutes
CAPACITY = 8           # max customers in the system (queue + servers)
S2_THRESHOLD = 3       # Server 2 starts only if at least this many are waiting

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'params.json')
with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


class _Cust:
    __slots__ = ('id', 'arr', 'start', 'dep', 'total')

    def __init__(self, cid, arr):
        self.id = cid
        self.arr = arr        # arrival time (period-relative)
        self.start = None     # service start time
        self.dep = None       # departure time = start + total
        self.total = None     # full service requirement


def _draw_service(rng, mu, sigma):
    """Unconditional lognormal service requirement."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_full_given_elapsed(rng, mu, sigma, e):
    """Full requirement S of a customer in service with elapsed e.

    e == 0: unconditional. e > 0: S drawn from the family conditioned on S > e by
    inversion: c = (ln e - mu)/sigma, W = P(Z > c), V ~ U(0,1), Z with P(Z > z) = W*V.
    No rejection sampling.
    """
    if e <= 0.0:
        return _draw_service(rng, mu, sigma)
    c = (math.log(e) - mu) / sigma
    w = norm.sf(c)
    v = 1.0 - rng.random()          # uniform on (0, 1]
    p = w * v
    z = norm.isf(p) if p > 0.0 else c
    return math.exp(mu + sigma * z)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['service_mu'])
    sigma = float(params['service_sigma'])
    fixed = fixed or {}
    fixed_arr = fixed.get('arrivals')
    fixed_svc = fixed.get('service')

    # ---- customer ids (defaults follow events.csv numbering) ----
    ids = state.get('ids') or {}
    q_ids = ids.get('queue')
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(state['queue']))]
    srv_ids = ids.get('servers')
    if srv_ids is None:
        srv_ids = [-100, -101]

    events = []

    def log(t, ev, cid, server):
        if record:
            events.append((t, ev, cid, server))

    # ---- service requirements for customers who start at or after t_start ----
    svc_pos = 0

    def next_requirement():
        nonlocal svc_pos
        if fixed_svc is not None and svc_pos < len(fixed_svc):
            s = float(fixed_svc[svc_pos])
            svc_pos += 1
            return s
        return _draw_service(rng, mu, sigma)

    # ---- state at t_start ----
    queue = [_Cust(int(q_ids[i]), float(a)) for i, a in enumerate(state['queue'])]
    servers = [None, None]
    s2_spans = []            # (start, dep) of every Server 2 service
    times_in_system = []     # time in system of customers who depart in the window
    n_balk = 0

    for k in range(2):
        s = state['servers'][k]
        if s is None:
            continue
        cid = srv_ids[k]
        if cid is None:
            cid = -100 - k
        c = _Cust(int(cid), float(s['arr']))
        e = float(s['elapsed'])
        if s.get('total') is None:
            total = _draw_full_given_elapsed(rng, mu, sigma, e)
        else:
            total = float(s['total'])
        c.total = total
        c.start = t_start - e
        c.dep = t_start + max(total - e, 0.0)
        servers[k] = c
        if k == 1:
            s2_spans.append((c.start, c.dep))

    # ---- arrivals ----
    if fixed_arr is not None:
        pending = sorted((float(a), i) for i, a in enumerate(fixed_arr)
                         if float(a) >= t_start)
    else:
        pending = []
        lam = float(params['arrival_rate'][period])
        if lam > 0.0:
            t = t_start
            k = 0
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= PERIOD_LENGTH:
                    break
                pending.append((t, k))
                k += 1
    pi = 0

    # ---- rules ----
    def start_service(c, k, t):
        c.start = t
        c.total = next_requirement()
        c.dep = t + c.total
        servers[k] = c
        if k == 1:
            s2_spans.append((c.start, c.dep))
        log(t, 'start', c.id, k + 1)

    def server1_rule(t):
        # Server 1: idle and queue not empty -> head of queue (longest waiting).
        if servers[0] is None and queue:
            start_service(queue.pop(0), 0, t)

    def server2_check(t):
        # Server 2: starts only if >= 3 waiting; takes the head of the queue
        # (the same customer Server 1 would take).
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(queue.pop(0), 1, t)

    def process_instant(t, s2_forced):
        nonlocal pi, n_balk
        # Step 1: departures at t (Server 1 first).
        s2_freed = False
        for k in (0, 1):
            c = servers[k]
            if c is not None and c.dep == t:
                log(t, 'depart', c.id, k + 1)
                times_in_system.append(t - c.arr)
                servers[k] = None
                if k == 1:
                    s2_freed = True
        # Step 2: dispatch. Server 1 rule, then Server 2 check (when Server 2 has
        # just become idle, or at the start of the simulation).
        server1_rule(t)
        if s2_forced or s2_freed:
            server2_check(t)
        # Step 3: arrivals at t, by (time, id).
        while pi < len(pending) and pending[pi][0] == t:
            a, cid = pending[pi]
            pi += 1
            busy = (servers[0] is not None) + (servers[1] is not None)
            if len(queue) + busy >= CAPACITY:
                log(t, 'balk', cid, None)
                n_balk += 1
            else:
                log(t, 'arrive', cid, None)
                queue.append(_Cust(cid, a))
                server1_rule(t)
                server2_check(t)

    # ---- event loop over instants t_start <= t < t_stop ----
    if t_start < t_stop:
        process_instant(t_start, True)
        while True:
            cand = [c.dep for c in servers if c is not None]
            if pi < len(pending):
                cand.append(pending[pi][0])
            if not cand:
                break
            t = min(cand)
            if t >= t_stop:
                break
            process_instant(t, False)

    # ---- outputs over [t_start, t_stop) ----
    window = t_stop - t_start
    y1 = sum(times_in_system) / len(times_in_system) if times_in_system else float('nan')
    if window > 0:
        busy2 = 0.0
        for s, d in s2_spans:
            lo = max(s, t_start)
            hi = min(d, t_stop)
            if hi > lo:
                busy2 += hi - lo
        y2 = busy2 / window
    else:
        y2 = float('nan')

    result = {'y': (float(y1), float(y2)), 'n_balk': int(n_balk)}

    if record:
        result['events'] = events
        srv_state = []
        srv_ids_out = []
        for k in range(2):
            c = servers[k]
            if c is None:
                srv_state.append(None)
                srv_ids_out.append(None)
            else:
                srv_state.append({'arr': c.arr, 'elapsed': t_stop - c.start, 'total': c.total})
                srv_ids_out.append(c.id)
        result['state'] = {
            'queue': [c.arr for c in queue],
            'servers': srv_state,
            'ids': {'queue': [c.id for c in queue], 'servers': srv_ids_out},
        }
    return result
