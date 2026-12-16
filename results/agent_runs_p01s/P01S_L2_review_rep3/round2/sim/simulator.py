"""Discrete-event simulation of the two-server help desk (logic as in CLAUDE.md).

Times are minutes relative to the period start.
"""
import json
import math
import os

from scipy.stats import norm

CAPACITY = 8              # max customers in system (waiting + in service)
OVERFLOW_THRESHOLD = 3    # Server 2 starts only if at least this many are waiting
INF = math.inf

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), 'r', encoding='utf-8') as _fh:
    _DEFAULT_PARAMS = json.load(_fh)


def _draw_fresh(rng, mu, sigma):
    """Ordinary lognormal draw: X = exp(mu + sigma Z)."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_total_given_elapsed(rng, mu, sigma, e):
    """Total requirement X drawn from the lognormal conditioned on X > e.

    F is the lognormal cdf; U ~ Uniform[F(e), 1); X = F^-1(U).
    If e = 0 this is an ordinary lognormal draw.
    """
    if e <= 0.0:
        return _draw_fresh(rng, mu, sigma)
    f_e = norm.cdf((math.log(e) - mu) / sigma)
    u = rng.uniform(f_e, 1.0)
    return math.exp(mu + sigma * norm.ppf(u))


class _ArrivalSource:
    """Arrivals of the period: fixed list, or simulated Poisson(lambda_p) from t_start."""

    def __init__(self, fixed_arrivals, t_start, lam, rng):
        self._rng = rng
        self._scale = (1.0 / lam) if lam > 0 else None
        if fixed_arrivals is not None:
            items = sorted((float(a), i) for i, a in enumerate(fixed_arrivals))
            self._items = [it for it in items if it[0] >= t_start]
            self._pos = 0
            self._fixed = True
        else:
            self._fixed = False
            self._next_id = 0
            self._next_t = (t_start + rng.exponential(self._scale)) if self._scale else INF

    def peek(self):
        if self._fixed:
            return self._items[self._pos][0] if self._pos < len(self._items) else INF
        return self._next_t

    def pop(self):
        """Return (time, customer_id) of the next arrival and advance."""
        if self._fixed:
            it = self._items[self._pos]
            self._pos += 1
            return it
        t, cid = self._next_t, self._next_id
        self._next_id += 1
        self._next_t = (t + self._rng.exponential(self._scale)) if self._scale else INF
        return t, cid


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    par = _DEFAULT_PARAMS if params is None else params
    lam = float(par['lambda'][period])
    mu = float(par['mu'])
    sigma = float(par['sigma'])
    t_start = float(t_start)
    t_stop = float(t_stop)
    if t_stop < t_start:
        raise ValueError('t_stop must not be before t_start')

    fixed = fixed or {}
    fixed_arrivals = fixed.get('arrivals')
    fixed_service = fixed.get('service')

    # ---- customer ids -------------------------------------------------------
    servers_in = state['servers']
    ids_in = state.get('ids') or {}
    queue_ids = ids_in.get('queue')
    if queue_ids is None:
        queue_ids = [-(i + 1) for i in range(len(state['queue']))]
    server_ids = ids_in.get('servers')
    if server_ids is None:
        server_ids = [(-100 if servers_in[0] is not None else None),
                      (-101 if servers_in[1] is not None else None)]

    # ---- initial state ------------------------------------------------------
    queue = [{'arr': float(a), 'id': queue_ids[i]} for i, a in enumerate(state['queue'])]
    srv = [None, None]        # each: {'arr','id','start','end','total'}
    s2_intervals = []         # (start, end) of every Server 2 service (for y2)

    for k in (0, 1):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            total = _draw_total_given_elapsed(rng, mu, sigma, e)
        total = float(total)
        remaining = total - e
        if remaining < -1e-12:
            raise ValueError('elapsed service exceeds total requirement')
        remaining = max(remaining, 0.0)
        cust = {'arr': float(s['arr']), 'id': server_ids[k],
                'start': t_start - e, 'end': t_start + remaining, 'total': total}
        srv[k] = cust
        if k == 1:
            s2_intervals.append((cust['start'], cust['end']))

    # ---- helpers ------------------------------------------------------------
    events = [] if record else None
    departures = []           # time in system of each customer departing in window
    n_balk = 0
    arrivals = _ArrivalSource(fixed_arrivals, t_start, lam, rng)
    service_ptr = 0

    def draw_service():
        nonlocal service_ptr
        if fixed_service is not None and service_ptr < len(fixed_service):
            x = float(fixed_service[service_ptr])
            service_ptr += 1
            return x
        return _draw_fresh(rng, mu, sigma)

    def start_service(k, cust, t):
        total = draw_service()
        end = t + total
        srv[k] = {'arr': cust['arr'], 'id': cust['id'], 'start': t,
                  'end': end, 'total': total}
        if record:
            events.append((t, 'start', cust['id'], k + 1))
        if k == 1:
            s2_intervals.append((t, end))

    def complete(k, t):
        s = srv[k]
        srv[k] = None
        if record:
            events.append((t, 'depart', s['id'], k + 1))
        departures.append(t - s['arr'])
        if k == 0:
            # Server 1 rule: take the front of the queue if any.
            if queue:
                start_service(0, queue.pop(0), t)
        else:
            # Server 2 check: at least OVERFLOW_THRESHOLD waiting; take the front.
            if len(queue) >= OVERFLOW_THRESHOLD:
                start_service(1, queue.pop(0), t)

    def arrive(t, cid):
        nonlocal n_balk
        in_system = len(queue) + (srv[0] is not None) + (srv[1] is not None)
        if in_system >= CAPACITY:
            n_balk += 1
            if record:
                events.append((t, 'balk', cid, None))
            return
        queue.append({'arr': t, 'id': cid})
        if record:
            events.append((t, 'arrive', cid, None))
        # Server 1 rule
        if srv[0] is None and queue:
            start_service(0, queue.pop(0), t)
        # Server 2 check: take the front of the queue
        if srv[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
            start_service(1, queue.pop(0), t)

    # ---- event loop ---------------------------------------------------------
    while True:
        t1 = srv[0]['end'] if srv[0] is not None else INF
        t2 = srv[1]['end'] if srv[1] is not None else INF
        ta = arrivals.peek()
        t = min(t1, t2, ta)
        if t >= t_stop or t == INF:
            break
        # 1. service completions: Server 1 then Server 2
        if t1 == t:
            complete(0, t)
        if t2 == t:
            complete(1, t)
        # 2. arrivals at time t, in order
        while arrivals.peek() == t:
            ta_, cid = arrivals.pop()
            arrive(ta_, cid)

    # ---- outputs over [t_start, t_stop) -------------------------------------
    if departures:
        y1 = sum(departures) / len(departures)
    else:
        y1 = float('nan')
    window = t_stop - t_start
    if window > 0:
        busy = 0.0
        for s_, e_ in s2_intervals:
            lo = max(s_, t_start)
            hi = min(e_, t_stop)
            if hi > lo:
                busy += hi - lo
        y2 = busy / window
    else:
        y2 = float('nan')

    out = {'y': (y1, y2), 'n_balk': int(n_balk)}

    if record:
        end_servers = []
        end_ids = []
        for k in (0, 1):
            s = srv[k]
            if s is None:
                end_servers.append(None)
                end_ids.append(None)
            else:
                end_servers.append({'arr': s['arr'], 'elapsed': t_stop - s['start'],
                                    'total': s['total']})
                end_ids.append(s['id'])
        out['events'] = events
        out['state'] = {
            'queue': [c['arr'] for c in queue],
            'servers': end_servers,
            'ids': {'queue': [c['id'] for c in queue], 'servers': end_ids},
        }
    return out
