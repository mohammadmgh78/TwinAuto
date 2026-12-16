"""Discrete-event simulator of the help desk (see CLAUDE.md, System description).

Entry point: simulate_period(state, period, fixed, rng, params=None, ...).
"""
import json
import math
from collections import deque
from pathlib import Path

from scipy.special import ndtr, ndtri  # standard normal CDF and its inverse

CAPACITY = 8              # max customers in the system (queue + in service)
S2_MIN_WAITING = 3        # Server 2 starts only if at least this many are waiting
N_PERIODS = 16
PERIOD_MINUTES = 30.0
INF = float('inf')

_PARAMS_PATH = Path(__file__).resolve().parent / 'params.json'
with open(_PARAMS_PATH, 'r', encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    rates = [float(x) for x in params['arrival_rates']]
    if len(rates) != N_PERIODS:
        raise ValueError('params["arrival_rates"] must have 16 entries')
    ln_m = float(params['lognormal_m'])
    ln_sd = float(params['lognormal_s'])
    period = int(period)
    if not 0 <= period < N_PERIODS:
        raise ValueError('period must be 0..15')

    t0 = float(t_start)
    t1 = float(t_stop)
    if t1 < t0:
        raise ValueError('t_stop must be >= t_start')

    fixed = fixed or {}
    fixed_arr = fixed.get('arrivals')
    fixed_svc = fixed.get('service')

    events = [] if record else None

    def log(t, ev, cust, server):
        if record:
            events.append((float(t), ev, cust, server))

    # ------------------------------------------------------------------
    # Service requirements: fixed list in start order, then lognormal draws
    # S = exp(m + s*Z).
    # ------------------------------------------------------------------
    svc_pos = [0]

    def next_service_requirement():
        if fixed_svc is not None and svc_pos[0] < len(fixed_svc):
            v = float(fixed_svc[svc_pos[0]])
            svc_pos[0] += 1
            return v
        return float(math.exp(ln_m + ln_sd * rng.standard_normal()))

    def requirement_given_exceeds(e):
        """Lognormal requirement conditioned on exceeding elapsed e:
        u ~ Uniform(F(e), 1), requirement = F^-1(u)."""
        if e > 0.0:
            f_e = float(ndtr((math.log(e) - ln_m) / ln_sd))
        else:
            f_e = 0.0
        u = float(rng.uniform(f_e, 1.0))
        return float(math.exp(ln_m + ln_sd * float(ndtri(u))))

    # ------------------------------------------------------------------
    # Arrivals.
    # ------------------------------------------------------------------
    def draw_arrival(t_from):
        """Next simulated arrival after t_from (piecewise-constant rate).
        Returns INF if no arrival before t1 (only arrivals before t1 matter)."""
        t = t_from
        while t < t1:
            k = int(math.floor(t / PERIOD_MINUTES))
            boundary = (k + 1) * PERIOD_MINUTES
            lam = rates[(period + k) % N_PERIODS]
            if lam > 0.0:
                cand = t + float(rng.exponential(1.0 / lam))
                if cand < boundary:
                    return cand
            t = boundary
        return INF

    if fixed_arr is not None:
        pend = sorted(
            ((float(a), i) for i, a in enumerate(fixed_arr) if float(a) >= t0),
            key=lambda x: (x[0], x[1]),
        )
        arr_pos = [0]

        def head_arrival():
            if arr_pos[0] < len(pend):
                return pend[arr_pos[0]]
            return (INF, None)

        def advance_arrival():
            arr_pos[0] += 1
    else:
        nxt = [draw_arrival(t0), 0]   # [time, id] of next arrival
        counter = [1]

        def head_arrival():
            return (nxt[0], nxt[1])

        def advance_arrival():
            nxt[0] = draw_arrival(nxt[0])
            nxt[1] = counter[0]
            counter[0] += 1

    # ------------------------------------------------------------------
    # System state.
    # ------------------------------------------------------------------
    queue = deque()                 # entries: (arrival_time, customer_id)
    servers = [None, None]          # entries: dict(arr, id, start, total, dep)
    spans_s2 = []                   # (start, scheduled departure) of Server 2 services
    n_balk = 0
    dep_sum = 0.0
    dep_count = 0

    ids = state.get('ids') or {}
    q_arr = list(state.get('queue') or [])
    q_ids = ids.get('queue')
    if q_ids is None or len(q_ids) != len(q_arr):
        q_ids = [-1 - i for i in range(len(q_arr))]
    for a, cid in zip(q_arr, q_ids):
        queue.append((float(a), int(cid)))

    s_states = list(state.get('servers') or [None, None])
    s_ids = ids.get('servers')
    default_sids = [-100, -101]
    for k in range(2):
        s = s_states[k] if k < len(s_states) else None
        if s is None:
            continue
        cid = None
        if s_ids is not None and k < len(s_ids):
            cid = s_ids[k]
        if cid is None:
            cid = default_sids[k]
        arr = float(s['arr'])
        elapsed = float(s['elapsed'])
        start = t0 - elapsed
        total = s.get('total')
        if total is None:
            total = requirement_given_exceeds(elapsed)
            remaining = max(0.0, total - elapsed)
        else:
            total = float(total)
            remaining = max(0.0, total - elapsed)
        dep = t0 + remaining
        servers[k] = {'arr': arr, 'id': int(cid), 'start': start,
                      'total': total, 'dep': dep}
        if k == 1:
            spans_s2.append((start, dep))

    # ------------------------------------------------------------------
    # Rules.
    # ------------------------------------------------------------------
    def start_service(k, t, cust):
        svc = next_service_requirement()
        arr_t, cid = cust
        servers[k] = {'arr': arr_t, 'id': cid, 'start': t,
                      'total': svc, 'dep': t + svc}
        log(t, 'start', cid, k + 1)
        if k == 1:
            spans_s2.append((t, t + svc))

    def server1_rule(t):
        if servers[0] is None and queue:
            start_service(0, t, queue.popleft())

    def server2_rule(t):
        if servers[1] is None and len(queue) >= S2_MIN_WAITING:
            start_service(1, t, queue.popleft())

    # ------------------------------------------------------------------
    # Event loop. At equal times, departures come before arrivals,
    # Server 1's departure before Server 2's.
    # ------------------------------------------------------------------
    while True:
        dep_k = None
        dep_t = INF
        for k in (0, 1):
            s = servers[k]
            if s is not None and s['dep'] < dep_t:
                dep_k = k
                dep_t = s['dep']
        arr_t, arr_id = head_arrival()

        if dep_k is not None and dep_t <= arr_t:
            if dep_t >= t1:
                break
            s = servers[dep_k]
            servers[dep_k] = None
            log(dep_t, 'depart', s['id'], dep_k + 1)
            dep_sum += dep_t - s['arr']
            dep_count += 1
            server1_rule(dep_t)
            if dep_k == 1:
                server2_rule(dep_t)
        elif arr_t < t1:
            advance_arrival()
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                log(arr_t, 'balk', arr_id, None)
            else:
                log(arr_t, 'arrive', arr_id, None)
                queue.append((arr_t, arr_id))
                server1_rule(arr_t)
                server2_rule(arr_t)
        else:
            break

    # ------------------------------------------------------------------
    # Outputs over [t0, t1).
    # ------------------------------------------------------------------
    y1 = dep_sum / dep_count if dep_count > 0 else float('nan')

    busy_s2 = 0.0
    for s_start, s_end in spans_s2:
        lo = max(s_start, t0)
        hi = min(s_end, t1)
        if hi > lo:
            busy_s2 += hi - lo
    window = t1 - t0
    y2 = busy_s2 / window if window > 0 else float('nan')

    out = {'y': (y1, y2), 'n_balk': int(n_balk)}

    if record:
        out['events'] = events
        out['state'] = {
            'queue': [a for a, _ in queue],
            'servers': [
                None if s is None else
                {'arr': s['arr'], 'elapsed': t1 - s['start'], 'total': s['total']}
                for s in servers
            ],
            'ids': {
                'queue': [cid for _, cid in queue],
                'servers': [None if s is None else s['id'] for s in servers],
            },
        }
    return out
