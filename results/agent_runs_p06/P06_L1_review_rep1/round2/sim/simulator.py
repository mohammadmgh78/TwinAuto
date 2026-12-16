"""Discrete-event simulator of the three-agent call centre.

Logic and input models follow CLAUDE.md, System description. Parameters come
from fit.py (sim/params.json, loaded once at import unless passed in).
"""

import json
import math
import os

import numpy as np
from scipy.stats import norm

N_AGENTS = 3
STANDARD_PATIENCE = 5.0  # minutes; the rule-1 threshold is 5 - 0.5 * n_S

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')


def _load_default_params():
    try:
        with open(_PARAMS_PATH, 'r', encoding='utf-8') as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None


_DEFAULT_PARAMS = _load_default_params()


def _poisson_times(rng, rate, t0, t1):
    """Arrival times of a Poisson process of the given rate (per minute) in [t0, t1)."""
    times = []
    if rate <= 0.0:
        return times
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            return times
        times.append(t)


def _remaining_total(e, mu, sigma, rng):
    """Total requirement X of the lognormal conditioned on X > e (elapsed e).

    z_e = (ln e - mu) / sigma; Z = -Phi^{-1}(U * Phi(-z_e)); X = exp(mu + sigma Z).
    For e = 0, Phi(-z_e) = 1.
    """
    u = rng.random()
    while u <= 0.0:
        u = rng.random()
    if e <= 0.0:
        tail = 1.0
    else:
        z_e = (math.log(e) - mu) / sigma
        tail = norm.cdf(-z_e)
    arg = u * tail
    if arg <= 0.0:
        arg = np.finfo(float).tiny
    z = -norm.ppf(arg)
    return math.exp(mu + sigma * z)


def _choose_index(queue, t):
    """Index in the queue of the customer a freed agent takes at time t.

    Called before the chosen customer leaves the queue, so n_S counts the
    Standard customers waiting at time t, including the earliest one.
    """
    first_s = None
    first_p = None
    n_s = 0
    for idx, c in enumerate(queue):
        if c['cls'] == 'S':
            n_s += 1
            if first_s is None:
                first_s = idx
        elif first_p is None:
            first_p = idx
    # Rule 1: earliest Standard has waited at least 5 - 0.5 * n_S minutes.
    if first_s is not None and t - queue[first_s]['arr'] >= STANDARD_PATIENCE - 0.5 * n_s:
        return first_s
    # Rule 2: earliest Premium.
    if first_p is not None:
        return first_p
    # Rule 3: earliest Standard.
    return first_s


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        if _DEFAULT_PARAMS is None:
            raise RuntimeError('no params given and sim/params.json not found; run fit.py first')
        params = _DEFAULT_PARAMS

    mu = float(params['mu'])
    sigma = float(params['sigma'])
    p = int(period)
    rate = {'P': float(params['rate_P'][p]), 'S': float(params['rate_S'][p])}

    fixed = fixed or {}
    fixed_arr = {'P': fixed.get('arrivals_premium'), 'S': fixed.get('arrivals_standard')}
    fixed_service = fixed.get('service')

    t0 = float(t_start)
    t1 = float(t_stop)

    # ---- initial state and ids -------------------------------------------
    servers_in = state['servers']
    queue_init = state.get('queue') or []
    ids = state.get('ids') or {}
    queue_ids = ids.get('queue')
    server_ids = ids.get('servers')
    if queue_ids is None:
        queue_ids = [-(k + 1) for k in range(len(queue_init))]
    if server_ids is None:
        server_ids = [(-100 - a) if servers_in[a] is not None else None
                      for a in range(N_AGENTS)]

    # ---- arrivals of the window, with customer ids ------------------------
    prio = {'P': 0, 'S': 1}
    if fixed_arr['P'] is not None and fixed_arr['S'] is not None:
        # ids are positions among all arrivals of the whole period
        combined = []
        for cls in ('P', 'S'):
            for k, t in enumerate(fixed_arr[cls]):
                combined.append((float(t), prio[cls], k, cls))
        combined.sort(key=lambda x: (x[0], x[1], x[2]))
        arrivals = [(t, cls, idx) for idx, (t, _, _, cls) in enumerate(combined)
                    if t0 <= t < t1]
    else:
        # arrivals from t_start on are numbered 0, 1, 2, ... in order of time
        combined = []
        for cls in ('P', 'S'):
            if fixed_arr[cls] is not None:
                times = [float(t) for t in fixed_arr[cls] if t0 <= float(t) < t1]
            else:
                times = _poisson_times(rng, rate[cls], t0, t1)
            combined.extend((t, prio[cls], k, cls) for k, t in enumerate(times))
        combined.sort(key=lambda x: (x[0], x[1], x[2]))
        arrivals = [(t, cls, idx) for idx, (t, _, _, cls) in enumerate(combined)]

    # ---- simulation state --------------------------------------------------
    agents = [None] * N_AGENTS        # each: dict or None
    queue = []                        # waiting customers, earliest arrival first
    waits = {'P': [], 'S': []}
    events = [] if record else None
    svc_state = {'i': 0}

    def draw_service():
        i = svc_state['i']
        if fixed_service is not None and i < len(fixed_service):
            svc_state['i'] = i + 1
            return float(fixed_service[i])
        return math.exp(mu + sigma * rng.standard_normal())

    def begin_service(cust, a, t):
        s = draw_service()
        agents[a] = {'id': cust['id'], 'cls': cust['cls'], 'arr': cust['arr'],
                     'base': t, 'e0': 0.0, 'total': s, 'depart': t + s}
        if record:
            events.append((t, 'start', cust['id'], a + 1, cust['cls']))
        waits[cust['cls']].append(t - cust['arr'])

    # customers waiting at t_start
    for k, c in enumerate(queue_init):
        queue.append({'id': queue_ids[k], 'arr': float(c['arr']), 'cls': c['cls']})

    # customers in service at t_start
    for a in range(N_AGENTS):
        s = servers_in[a]
        if s is None:
            continue
        e = float(s['elapsed'])
        if s.get('total') is not None:
            total = float(s['total'])
        else:
            total = _remaining_total(e, mu, sigma, rng)
        agents[a] = {'id': server_ids[a], 'cls': s['cls'], 'arr': float(s['arr']),
                     'base': t0, 'e0': e, 'total': total,
                     'depart': t0 + max(0.0, total - e)}

    # ---- event loop --------------------------------------------------------
    ai = 0
    n_arr = len(arrivals)
    while True:
        # next departure: key (time, 0, agent) -> departures first, by agent number
        dep_key = None
        for a in range(N_AGENTS):
            ag = agents[a]
            if ag is not None:
                cand = (ag['depart'], 0, a)
                if dep_key is None or cand < dep_key:
                    dep_key = cand
        # next arrival: key (time, 1, position) -> after departures, Premium before Standard
        arr_key = (arrivals[ai][0], 1, ai) if ai < n_arr else None

        if dep_key is None and arr_key is None:
            break
        is_dep = arr_key is None or (dep_key is not None and dep_key < arr_key)
        t = dep_key[0] if is_dep else arr_key[0]
        if t >= t1:
            break

        if is_dep:
            a = dep_key[2]
            ag = agents[a]
            agents[a] = None
            if record:
                events.append((t, 'depart', ag['id'], a + 1, ag['cls']))
            if queue:
                j = _choose_index(queue, t)
                cust = queue.pop(j)
                begin_service(cust, a, t)
        else:
            _, cls, cid = arrivals[ai]
            ai += 1
            if record:
                events.append((t, 'arrive', cid, None, cls))
            cust = {'id': cid, 'cls': cls, 'arr': t}
            idle = next((a for a in range(N_AGENTS) if agents[a] is None), None)
            if idle is not None:
                begin_service(cust, idle, t)
            else:
                queue.append(cust)

    # ---- outputs -----------------------------------------------------------
    def mean_or_nan(xs):
        return float(sum(xs) / len(xs)) if xs else float('nan')

    y = (mean_or_nan(waits['P']), mean_or_nan(waits['S']))
    result = {'y': y}

    if record:
        state_out = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': [],
            'ids': {
                'queue': [c['id'] for c in queue],
                'servers': [ag['id'] if ag is not None else None for ag in agents],
            },
        }
        for ag in agents:
            if ag is None:
                state_out['servers'].append(None)
            else:
                state_out['servers'].append({
                    'arr': ag['arr'],
                    'cls': ag['cls'],
                    'elapsed': ag['e0'] + (t1 - ag['base']),
                    'total': ag['total'],
                })
        result['events'] = events
        result['state'] = state_out

    return result
