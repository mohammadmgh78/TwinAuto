"""Discrete-event simulator of the call centre (see CLAUDE.md, System description).

Three agents (1, 2, 3), one unlimited queue, Premium (P) and Standard (S) customers.
Logic, event ordering and recording follow the System description exactly.
"""
import json
import math
import os

from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')

with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

N_AGENTS = 3
S_WAIT_LIMIT = 5.0  # minutes: S* is taken when (w - arrival(S*)) + 0.5 * n_S >= 5


def _draw_service(rng, mu, sigma):
    """Full service requirement X = exp(mu + sigma * Z), Z standard normal from rng."""
    return float(math.exp(mu + sigma * float(rng.standard_normal())))


def _draw_remaining(rng, mu, sigma, e):
    """Total requirement X given it exceeds elapsed e: X = F^-1(U), U ~ Uniform(F(e), 1).

    F is the lognormal cdf. Returns X (the record of `total`)."""
    if e > 0.0:
        F = float(ndtr((math.log(e) - mu) / sigma))
    else:
        F = 0.0
    U = float(rng.uniform(F, 1.0))
    if U >= 1.0:  # guard against floating-point reaching exactly 1
        U = math.nextafter(1.0, 0.0)
    return float(math.exp(mu + sigma * float(ndtri(U))))


def _merge_fixed_arrivals(times_p, times_s):
    """Return list of (time, cls, index) for fixed lists, Premium first on ties."""
    out = [(float(t), 'P', i) for i, t in enumerate(times_p)]
    out += [(float(t), 'S', i) for i, t in enumerate(times_s)]
    out.sort(key=lambda x: (x[0], 0 if x[1] == 'P' else 1, x[2]))
    return out


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p['mu'])
    sigma = float(p['sigma'])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fa_p = fixed.get('arrivals_premium')
    fa_s = fixed.get('arrivals_standard')
    fserv = fixed.get('service')
    fserv = None if fserv is None else [float(x) for x in fserv]

    # ------------------------------------------------------------------
    # Service requirement: k-th starter (in window, processing order) takes
    # the k-th fixed value if available, otherwise a fresh model draw.
    # ------------------------------------------------------------------
    n_started = [0]

    def next_requirement():
        k = n_started[0]
        n_started[0] += 1
        if fserv is not None and k < len(fserv):
            return fserv[k]
        return _draw_service(rng, mu, sigma)

    # ------------------------------------------------------------------
    # Initial state at t_start
    # ------------------------------------------------------------------
    ids = state.get('ids')
    queue_in = state.get('queue') or []
    servers_in = list(state['servers'])
    if ids is None:
        q_ids = [-(i + 1) for i in range(len(queue_in))]
        s_ids = [-100 - k for k in range(N_AGENTS)]
    else:
        q_ids = list(ids['queue'])
        s_ids = list(ids['servers'])

    queue = []
    for i, c in enumerate(queue_in):
        queue.append({'id': q_ids[i], 'arr': float(c['arr']), 'cls': c['cls'],
                      'start': None, 'req': None})

    agents = [None] * N_AGENTS  # each: {'cust': dict, 'dep': float}
    for k in range(N_AGENTS):
        s = servers_in[k]
        if s is None:
            continue
        elapsed = float(s['elapsed'])
        total = s.get('total')
        start = t_start - elapsed
        if total is not None:
            total = float(total)
            dep = t_start + (total - elapsed)
            req = total
        else:
            X = _draw_remaining(rng, mu, sigma, elapsed)
            dep = t_start + max(X - elapsed, 0.0)
            req = X
        if dep < t_start:
            dep = t_start
        cust = {'id': s_ids[k], 'arr': float(s['arr']), 'cls': s['cls'],
                'start': start, 'req': req}
        agents[k] = {'cust': cust, 'dep': dep}

    # ------------------------------------------------------------------
    # Arrivals in the window
    # ------------------------------------------------------------------
    both_fixed = fa_p is not None and fa_s is not None
    if both_fixed:
        merged = _merge_fixed_arrivals(fa_p, fa_s)  # positions over whole period
        arrivals = [(t, c, i) for i, (t, c, _) in enumerate(merged)
                    if t_start <= t < t_stop]
    else:
        times_p = []
        times_s = []
        if fa_p is not None:
            times_p = [float(t) for t in fa_p if t_start <= float(t) < t_stop]
        else:
            rate = float(p['premium_rates'][period])
            times_p = _poisson_times(rng, rate, t_start, t_stop)
        if fa_s is not None:
            times_s = [float(t) for t in fa_s if t_start <= float(t) < t_stop]
        else:
            rate = float(p['standard_rates'][period])
            times_s = _poisson_times(rng, rate, t_start, t_stop)
        merged = _merge_fixed_arrivals(times_p, times_s)
        arrivals = [(t, c, i) for i, (t, c, _) in enumerate(merged)]
    # arrivals: list of (time, cls, id) in processing order
    n_arr = len(arrivals)
    arr_ptr = 0

    # ------------------------------------------------------------------
    # Bookkeeping
    # ------------------------------------------------------------------
    events = []
    waits = {'P': [], 'S': []}

    def rec(t, ev, cid, agent, cls):
        if record:
            events.append((t, ev, cid, agent, cls))

    def take_next(w):
        """Agent-free rule: index in queue of the customer to take at time w."""
        # S*: earliest-arrived Standard (queue is in arrival order, so the first S;
        # on a tie of arrival times the earlier one in queue order wins).
        s_idx = None
        n_s = 0
        for i, c in enumerate(queue):
            if c['cls'] == 'S':
                n_s += 1
                if s_idx is None:
                    s_idx = i
        if s_idx is not None and (w - queue[s_idx]['arr']) + 0.5 * n_s >= S_WAIT_LIMIT:
            return s_idx
        # Premium who arrived earliest; on ties the earlier one in queue order.
        p_idx = None
        for i, c in enumerate(queue):
            if c['cls'] == 'P':
                if p_idx is None or c['arr'] < queue[p_idx]['arr']:
                    p_idx = i
        if p_idx is not None:
            return p_idx
        return s_idx

    def start_customer(k, cust, t):
        cust['start'] = t
        cust['req'] = next_requirement()
        agents[k] = {'cust': cust, 'dep': t + cust['req']}
        rec(t, 'start', cust['id'], k + 1, cust['cls'])
        if t_start <= t < t_stop:
            waits[cust['cls']].append(t - cust['arr'])

    def depart_and_refill(k, t):
        c = agents[k]['cust']
        rec(t, 'depart', c['id'], k + 1, c['cls'])
        agents[k] = None
        if queue:
            idx = take_next(t)
            nxt = queue.pop(idx)
            start_customer(k, nxt, t)

    def departure_stage(t):
        # agent-number order; a zero-requirement start departs in this same stage
        for k in range(N_AGENTS):
            while agents[k] is not None and agents[k]['dep'] == t:
                depart_and_refill(k, t)

    # ------------------------------------------------------------------
    # Main event loop
    # ------------------------------------------------------------------
    while True:
        cand = [a['dep'] for a in agents if a is not None]
        if arr_ptr < n_arr:
            cand.append(arrivals[arr_ptr][0])
        if not cand:
            break
        t = min(cand)
        if t >= t_stop:
            break

        # 1. departures at t
        departure_stage(t)

        # 2. arrivals at t (Premium before Standard on ties)
        while arr_ptr < n_arr and arrivals[arr_ptr][0] == t:
            at, cls, cid = arrivals[arr_ptr]
            arr_ptr += 1
            cust = {'id': cid, 'arr': at, 'cls': cls, 'start': None, 'req': None}
            rec(at, 'arrive', cid, None, cls)
            idle = None
            for k in range(N_AGENTS):
                if agents[k] is None:
                    idle = k
                    break
            if idle is not None:
                start_customer(idle, cust, at)
                # zero requirement: departs at this same instant
                while agents[idle] is not None and agents[idle]['dep'] == at:
                    depart_and_refill(idle, at)
            else:
                queue.append(cust)

    # ------------------------------------------------------------------
    # Outputs
    # ------------------------------------------------------------------
    def mean_or_nan(xs):
        return sum(xs) / len(xs) if xs else float('nan')

    y1 = mean_or_nan(waits['P'])
    y2 = mean_or_nan(waits['S'])
    result = {'y': (y1, y2)}

    if record:
        end_servers = []
        end_server_ids = []
        for k in range(N_AGENTS):
            a = agents[k]
            if a is None:
                end_servers.append(None)
                end_server_ids.append(None)
            else:
                c = a['cust']
                end_servers.append({'arr': c['arr'], 'cls': c['cls'],
                                    'elapsed': t_stop - c['start'],
                                    'total': c['req']})
                end_server_ids.append(c['id'])
        end_state = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': end_servers,
            'ids': {'queue': [c['id'] for c in queue], 'servers': end_server_ids},
        }
        result['events'] = events
        result['state'] = end_state

    return result


def _poisson_times(rng, rate, t_start, t_stop):
    """Arrival times of a Poisson process of the given rate in [t_start, t_stop)."""
    times = []
    if rate <= 0.0:
        return times
    t = t_start
    while True:
        t += float(rng.exponential(1.0 / rate))
        if t >= t_stop:
            break
        times.append(t)
    return times
