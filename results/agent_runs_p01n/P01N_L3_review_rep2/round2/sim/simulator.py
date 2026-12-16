"""Discrete-event simulator of the two-server help desk.

Implements the System description in CLAUDE.md:
  - capacity 8 in system (waiting + in service); arrival at 8 balks;
  - FCFS single queue; non-preemptive service;
  - Server 1 starts the queue front whenever idle and queue non-empty;
  - Server 2 starts the queue front only when idle and at least 3 are waiting
    (front included), checked at service completion and at each join while
    Server 2 is idle;
  - order at equal instants: departures (Server 1 before Server 2), then
    arrivals in id order; after each event apply Server 1 rule, then Server 2 rule.
  - service requirements lognormal: ln X ~ Normal(m, s^2).
"""
import json
import math
import os

from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
PERIOD_MINUTES = 30.0
CAPACITY = 8
S2_THRESHOLD = 3

with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _conditional_lognormal(e, m_log, s_log, rng):
    """Draw X from Lognormal(m_log, s_log) conditioned on X > e.
    F is the lognormal CDF; U ~ Uniform(F(e), 1); X = F^-1(U)."""
    e = float(e)
    if e > 0.0:
        f_e = float(ndtr((math.log(e) - m_log) / s_log))
    else:
        f_e = 0.0
    u = float(rng.uniform(f_e, 1.0))
    if u >= 1.0:  # guard against F(e) rounding to 1 (ndtri(1) is infinite)
        u = math.nextafter(1.0, 0.0)
    x = math.exp(m_log + s_log * float(ndtri(u)))
    return max(x, e)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    lam = float(params['lambda'][int(period)])
    m_log = float(params['m'])
    s_log = float(params['s'])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fx_arr = fixed.get('arrivals')
    fx_svc = fixed.get('service')

    events = [] if record else None
    win = t_stop - t_start

    def overlap(a, b):
        """Length of [a, b) intersected with the window [t_start, t_stop)."""
        return max(0.0, min(b, t_stop) - max(a, t_start))

    # ----- initial state -------------------------------------------------
    ids_in = state.get('ids') or {}
    q_arr = [float(a) for a in state.get('queue', [])]
    q_ids = ids_in.get('queue')
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(q_arr))]
    queue = [{'id': cid, 'arr': a} for a, cid in zip(q_arr, q_ids)]

    s_ids = ids_in.get('servers')
    if s_ids is None:
        s_ids = [-100, -101]
    servers = [None, None]
    for k in range(2):
        s = state['servers'][k]
        if s is None:
            continue
        elapsed = float(s['elapsed'])
        if s.get('total') is None:
            # X ~ lognormal conditioned on X > elapsed: U ~ Uniform(F(e), 1), X = F^-1(U).
            total = _conditional_lognormal(elapsed, m_log, s_log, rng)
            remaining = total - elapsed
        else:
            total = float(s['total'])
            remaining = total - elapsed
        servers[k] = {
            'id': s_ids[k],
            'arr': float(s['arr']),
            'start': t_start - elapsed,
            'dep': t_start + remaining,
            'total': total,
        }

    # ----- arrival stream -----------------------------------------------
    if fx_arr is not None:
        fixed_list = sorted((float(t), i) for i, t in enumerate(fx_arr) if float(t) >= t_start)
        fx_pos = [0]
        next_arr = [fixed_list[0] if fixed_list else None]

        def advance_arrival():
            fx_pos[0] += 1
            p = fx_pos[0]
            next_arr[0] = fixed_list[p] if p < len(fixed_list) else None
    else:
        sim_clock = [t_start]
        sim_count = [0]
        next_arr = [None]

        def _draw():
            if lam <= 0.0:
                return None
            sim_clock[0] += float(rng.exponential(1.0 / lam))
            if sim_clock[0] >= PERIOD_MINUTES:
                return None
            cid = sim_count[0]
            sim_count[0] += 1
            return (sim_clock[0], cid)

        next_arr[0] = _draw()

        def advance_arrival():
            next_arr[0] = _draw()

    # ----- counters and service-requirement source ----------------------
    svc_pos = [0]
    sum_ts = [0.0]
    n_dep = [0]
    n_balk = [0]
    busy2 = [0.0]

    def draw_requirement():
        if fx_svc is not None and svc_pos[0] < len(fx_svc):
            x = float(fx_svc[svc_pos[0]])
            svc_pos[0] += 1
            return x
        return float(rng.lognormal(mean=m_log, sigma=s_log))

    def start_service(k, t):
        cust = queue.pop(0)
        x = draw_requirement()
        servers[k] = {'id': cust['id'], 'arr': cust['arr'], 'start': t,
                      'dep': t + x, 'total': x}
        if record:
            events.append((t, 'start', cust['id'], k + 1))

    def apply_server_rules(t):
        # Server 1: start the front customer whenever idle and queue non-empty.
        if servers[0] is None and queue:
            start_service(0, t)
        # Server 2: start the front customer only if at least 5 are waiting.
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(1, t)

    def number_in_system():
        return len(queue) + (servers[0] is not None) + (servers[1] is not None)

    # Rules are applied once at t_start; this is a no-op for a consistent state.
    apply_server_rules(t_start)

    # ----- event loop ----------------------------------------------------
    while True:
        dep_k = None
        dep_t = math.inf
        for k in (0, 1):                      # Server 1 before Server 2 on ties
            s = servers[k]
            if s is not None and s['dep'] < dep_t:
                dep_t = s['dep']
                dep_k = k
        arr_t = next_arr[0][0] if next_arr[0] is not None else math.inf

        if dep_t <= arr_t:
            # Service completion (departures come before arrivals at equal times).
            if dep_k is None or dep_t >= t_stop:
                break
            s = servers[dep_k]
            servers[dep_k] = None
            if dep_k == 1:
                busy2[0] += overlap(s['start'], s['dep'])
            sum_ts[0] += dep_t - s['arr']
            n_dep[0] += 1
            if record:
                events.append((dep_t, 'depart', s['id'], dep_k + 1))
            apply_server_rules(dep_t)
        else:
            # Arrival.
            if arr_t >= t_stop:
                break
            t, cid = next_arr[0]
            if number_in_system() >= CAPACITY:
                n_balk[0] += 1
                if record:
                    events.append((t, 'balk', cid, None))
            else:
                queue.append({'id': cid, 'arr': t})
                if record:
                    events.append((t, 'arrive', cid, None))
                apply_server_rules(t)
            advance_arrival()

    # Server 2 service still in progress at t_stop.
    if servers[1] is not None:
        busy2[0] += overlap(servers[1]['start'], servers[1]['dep'])

    y1 = sum_ts[0] / n_dep[0] if n_dep[0] > 0 else float('nan')
    y2 = busy2[0] / win if win > 0 else float('nan')
    out = {'y': (y1, y2), 'n_balk': n_balk[0]}

    if record:
        q_out_ids = [c['id'] for c in queue]
        s_out = []
        s_out_ids = []
        for k in range(2):
            s = servers[k]
            if s is None:
                s_out.append(None)
                s_out_ids.append(None)
            else:
                s_out.append({'arr': s['arr'], 'elapsed': t_stop - s['start'],
                              'total': s['total']})
                s_out_ids.append(s['id'])
        out['events'] = events
        out['state'] = {
            'queue': [c['arr'] for c in queue],
            'servers': s_out,
            'ids': {'queue': q_out_ids, 'servers': s_out_ids},
        }
    return out
