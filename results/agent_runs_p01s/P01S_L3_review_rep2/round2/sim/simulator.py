"""Discrete-event simulator of the two-server help desk.

Implements the System description in CLAUDE.md:
  * two servers, one queue, at most 8 customers in the system (else balk);
  * Server 1 takes the front of the queue when idle;
  * Server 2 (overflow) takes the front of the queue when idle and >= 3 are waiting;
  * same-instant order: departures (Server 1, then Server 2), then arrivals by id;
  * service requirements lognormal(mu, sigma), with the conditioning rules for
    customers already in service at t_start and fixed service lists.
"""
import json
import math
import os
from collections import deque

from scipy.special import ndtr, ndtri

CAPACITY = 8
OVERFLOW_QUEUE = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['mu'])
    sigma = float(params['sigma'])
    lam = float(params['lambda'][int(period)])

    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fixed_arr = fixed.get('arrivals')
    fixed_svc = [float(v) for v in (fixed.get('service') or [])]
    svc_pos = 0

    # ------------------------------------------------------------------
    # Service requirements
    # ------------------------------------------------------------------
    def new_requirement():
        """Requirement for a customer whose service starts at or after t_start."""
        nonlocal svc_pos
        if svc_pos < len(fixed_svc):
            value = fixed_svc[svc_pos]
            svc_pos += 1
            return value
        return math.exp(mu + sigma * rng.standard_normal())  # rule (a)

    def initial_server(s, cid):
        """Server content at t_start; rules (b) and (c)."""
        if s is None:
            return None
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            if e > 0:  # rule (b): lognormal conditional on S > e
                c = (math.log(e) - mu) / sigma
                phi_c = ndtr(c)
                u = phi_c + (1.0 - phi_c) * rng.uniform()
                z = ndtri(u)
            else:  # e == 0: rule (a) without conditioning
                z = rng.standard_normal()
            total = math.exp(mu + sigma * z)
        else:  # rule (c)
            total = float(total)
        dep = max(t_start, t_start + (total - e))
        return {'arr': float(s['arr']), 'cid': cid, 'total': total,
                'base_e': e, 'base_t': t_start, 'dep': dep}

    # ------------------------------------------------------------------
    # Initial state and ids
    # ------------------------------------------------------------------
    ids = state.get('ids') or {}
    queue_state = [float(a) for a in (state.get('queue') or [])]
    q_ids = ids.get('queue')
    if q_ids is None:
        q_ids = [-(k + 1) for k in range(len(queue_state))]
    s_ids = ids.get('servers')
    if s_ids is None:
        s_ids = [-100, -101]
    servers_state = list(state['servers'])

    queue = deque((a, q_ids[k]) for k, a in enumerate(queue_state))
    srv = [initial_server(servers_state[0], s_ids[0]),
           initial_server(servers_state[1], s_ids[1])]

    # ------------------------------------------------------------------
    # Arrivals: list of (time, id) in processing order
    # ------------------------------------------------------------------
    if fixed_arr is not None:
        arrivals = sorted(
            ((float(a), i) for i, a in enumerate(fixed_arr)
             if t_start <= float(a) < t_stop),
            key=lambda x: (x[0], x[1]))
    else:
        arrivals = []
        if lam > 0:
            t = t_start + rng.exponential(1.0 / lam)
            k = 0
            while t < t_stop:
                arrivals.append((t, k))
                k += 1
                t += rng.exponential(1.0 / lam)
    n_arr = len(arrivals)

    # ------------------------------------------------------------------
    # Accumulators
    # ------------------------------------------------------------------
    events = [] if record else None
    y1_sum = 0.0
    y1_n = 0
    n_balk = 0
    busy2_time = 0.0
    last_t = t_start

    def advance(t):
        """Accumulate Server 2 busy time over [last_t, t) with the current state."""
        nonlocal busy2_time, last_t
        if srv[1] is not None:
            busy2_time += t - last_t
        last_t = t

    def start(i, arr, cid, t):
        """Server i (0 = Server 1, 1 = Server 2) starts customer (arr, cid) at t."""
        total = new_requirement()
        srv[i] = {'arr': arr, 'cid': cid, 'total': total,
                  'base_e': 0.0, 'base_t': t, 'dep': t + total}
        if events is not None:
            events.append((t, 'start', cid, i + 1))

    def depart(i, t):
        """Departure from server i at t, then that server's rule is checked."""
        nonlocal y1_sum, y1_n
        c = srv[i]
        srv[i] = None
        if events is not None:
            events.append((t, 'depart', c['cid'], i + 1))
        y1_sum += t - c['arr']
        y1_n += 1
        if i == 0:
            # Server 1 rule: take the front of the queue.
            if queue:
                a, cid = queue.popleft()
                start(0, a, cid, t)
        else:
            # Server 2 rule: take the front if at least 3 are waiting.
            if len(queue) >= OVERFLOW_QUEUE:
                a, cid = queue.popleft()
                start(1, a, cid, t)

    def arrive(a, cid, t):
        """Arrival (a == t) processed at t, including capacity and server checks."""
        nonlocal n_balk
        in_system = len(queue) + (srv[0] is not None) + (srv[1] is not None)
        if in_system >= CAPACITY:
            n_balk += 1
            if events is not None:
                events.append((t, 'balk', cid, None))
            return
        if events is not None:
            events.append((t, 'arrive', cid, None))
        queue.append((a, cid))
        # Server 1 rule first, then Server 2 rule.
        if srv[0] is None and queue:
            a1, c1 = queue.popleft()
            start(0, a1, c1, t)
        if srv[1] is None and len(queue) >= OVERFLOW_QUEUE:
            a2, c2 = queue.popleft()
            start(1, a2, c2, t)

    # ------------------------------------------------------------------
    # Main event loop
    # ------------------------------------------------------------------
    ap = 0
    while True:
        cand = [c['dep'] for c in srv if c is not None]
        if ap < n_arr:
            cand.append(arrivals[ap][0])
        if not cand:
            break
        t = min(cand)
        if t >= t_stop:
            break
        advance(t)

        # Step 1: departures at t, Server 1 first, then Server 2.
        while True:
            progressed = False
            if srv[0] is not None and srv[0]['dep'] <= t:
                depart(0, t)
                progressed = True
            if srv[1] is not None and srv[1]['dep'] <= t:
                depart(1, t)
                progressed = True
            if not progressed:
                break

        # Step 2: arrivals at t, in id order.
        while ap < n_arr and arrivals[ap][0] <= t:
            a, cid = arrivals[ap]
            ap += 1
            arrive(a, cid, t)

    advance(t_stop)

    window = t_stop - t_start
    y2 = busy2_time / window if window > 0 else float('nan')
    y1 = y1_sum / y1_n if y1_n > 0 else float('nan')
    result = {'y': (y1, y2), 'n_balk': n_balk}

    if record:
        servers_out = []
        sids = []
        for c in srv:
            if c is None:
                servers_out.append(None)
                sids.append(None)
            else:
                servers_out.append({
                    'arr': c['arr'],
                    'elapsed': c['base_e'] + (t_stop - c['base_t']),
                    'total': c['total'],
                })
                sids.append(c['cid'])
        result['events'] = events
        result['state'] = {
            'queue': [a for a, _ in queue],
            'servers': servers_out,
            'ids': {'queue': [c for _, c in queue], 'servers': sids},
        }
    return result
