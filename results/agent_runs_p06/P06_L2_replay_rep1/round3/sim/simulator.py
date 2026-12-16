"""Discrete-event simulator of the call centre (CLAUDE.md, System description).

Three agents (1, 2, 3), one unlimited queue, non-preemptive service.
Premium (P) and Standard (S) customers; see simulate_period() for the interface.
"""
import json
import math
import os
from statistics import NormalDist

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

PERIOD_LENGTH = 30.0
N_AGENTS = 3
STANDARD_PRIORITY_WAIT = 5.0  # minutes
_STD_NORMAL = NormalDist()


def _lognormal_cdf(x, mu, sigma):
    """F(x) for a lognormal: ln x ~ Normal(mu, sigma)."""
    if x <= 0.0:
        return 0.0
    return _STD_NORMAL.cdf((math.log(x) - mu) / sigma)


def _remaining_given_elapsed(e, mu, sigma, rng):
    """Remaining service time: X - e, where X is lognormal conditioned on exceeding e.
    X = F^-1(F(e) + U (1 - F(e))), U ~ Uniform(0, 1)."""
    fe = _lognormal_cdf(e, mu, sigma)
    u = rng.random()
    q = fe + u * (1.0 - fe)
    q = min(max(q, 1e-15), 1.0 - 1e-15)  # keep inside (0, 1) for inv_cdf
    x = math.exp(mu + sigma * _STD_NORMAL.inv_cdf(q))
    return max(x - e, 0.0)


def _poisson_times(rng, rate, t0, t_end):
    """Arrival times of a Poisson process of the given rate in (t0, t_end)."""
    times = []
    if rate <= 0.0:
        return times
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t_end:
            break
        times.append(t)
    return times


def _nan_mean(total, n):
    return total / n if n > 0 else float('nan')


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True.

    state:  {'queue': [{'arr','cls'}, ...], 'servers': [s1, s2, s3], 'ids': ids}
            times relative to the period start, state is just before events at t_start.
    period: period of the day, 0-15.
    fixed:  {'arrivals_premium': list|None, 'arrivals_standard': list|None,
             'service': list|None}
    rng:    numpy.random.Generator, used for all randomness.
    params: dict from fit(); None -> sim/params.json (loaded at import).
    """
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params['service_mu'])
    sigma = float(params['service_sigma'])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    # ------------------------------------------------------------------
    # Initial state
    # ------------------------------------------------------------------
    ids = state.get('ids')
    queue_in = state.get('queue') or []
    if ids is not None and ids.get('queue') is not None:
        queue_ids = list(ids['queue'])
    else:
        queue_ids = [-(i + 1) for i in range(len(queue_in))]
    if ids is not None and ids.get('servers') is not None:
        server_ids = list(ids['servers'])
    else:
        server_ids = [-100 - a for a in range(N_AGENTS)]

    queue = []
    for cid, c in zip(queue_ids, queue_in):
        queue.append({'id': cid, 'arr': float(c['arr']), 'cls': c['cls']})

    # agents[a] is None (idle) or a dict describing the customer in service.
    # svc_start: time service started (possibly before t_start for carried customers)
    # dep: departure time; total: full service requirement (for the state output)
    agents = [None] * N_AGENTS
    servers_in = state.get('servers') or [None] * N_AGENTS
    for a in range(N_AGENTS):
        s = servers_in[a]
        if s is None:
            continue
        e = float(s['elapsed'])
        total = s.get('total')
        if total is not None:
            total = float(total)
            remaining = max(total - e, 0.0)
        else:
            remaining = _remaining_given_elapsed(e, mu, sigma, rng)
            total = e + remaining
        agents[a] = {
            'id': server_ids[a],
            'arr': float(s['arr']),
            'cls': s['cls'],
            'svc_start': t_start - e,
            'dep': t_start + remaining,
            'total': total,
        }

    # ------------------------------------------------------------------
    # Arrivals: list of (time, cls, id) in processing order
    # ------------------------------------------------------------------
    ap = fixed.get('arrivals_premium')
    as_ = fixed.get('arrivals_standard')
    if ap is not None and as_ is not None:
        # Both fixed: id = position among all arrivals of the whole period.
        merged = [(float(t), 0, 'P') for t in ap] + [(float(t), 1, 'S') for t in as_]
        merged.sort(key=lambda x: (x[0], x[1]))
        arrivals = [(t, cls, i) for i, (t, _, cls) in enumerate(merged) if t >= t_start]
    else:
        p_times = ([float(t) for t in ap if float(t) >= t_start] if ap is not None
                   else _poisson_times(rng, float(params['premium_rates'][period]),
                                       t_start, PERIOD_LENGTH))
        s_times = ([float(t) for t in as_ if float(t) >= t_start] if as_ is not None
                   else _poisson_times(rng, float(params['standard_rates'][period]),
                                       t_start, PERIOD_LENGTH))
        merged = [(t, 0, 'P') for t in p_times] + [(t, 1, 'S') for t in s_times]
        merged.sort(key=lambda x: (x[0], x[1]))
        # Arrivals from t_start on are numbered 0, 1, 2, ... in order of time.
        arrivals = [(t, cls, i) for i, (t, _, cls) in enumerate(merged)]

    # ------------------------------------------------------------------
    # Service requirements: given list first, then fresh draws
    # ------------------------------------------------------------------
    service_list = fixed.get('service')
    service_idx = 0

    def draw_service():
        nonlocal service_idx
        if service_list is not None and service_idx < len(service_list):
            value = float(service_list[service_idx])
            service_idx += 1
            return value
        return rng.lognormal(mean=mu, sigma=sigma)

    # ------------------------------------------------------------------
    # Outputs and records
    # ------------------------------------------------------------------
    sum_wait = {'P': 0.0, 'S': 0.0}
    n_start = {'P': 0, 'S': 0}
    events = []

    def start_service(cust, a, t):
        svc = draw_service()
        agents[a] = {
            'id': cust['id'],
            'arr': cust['arr'],
            'cls': cust['cls'],
            'svc_start': t,
            'dep': t + svc,
            'total': svc,
        }
        wait = t - cust['arr']
        sum_wait[cust['cls']] += wait
        n_start[cust['cls']] += 1
        if record:
            events.append((t, 'start', cust['id'], a + 1, cust['cls']))

    def process_departure(a, t):
        cust = agents[a]
        if record:
            events.append((t, 'depart', cust['id'], a + 1, cust['cls']))
        agents[a] = None
        if not queue:
            return
        # Choice rule (CLAUDE.md, "Choice of the next customer").
        # queue is ordered by arrival time, so the first match is the longest-waiting one.
        idx_s = None
        idx_p = None
        n_s = 0
        for i, c in enumerate(queue):
            if c['cls'] == 'S':
                n_s += 1
                if idx_s is None:
                    idx_s = i
            elif idx_p is None:
                idx_p = i
        # Rule 1 threshold: 5 - 0.5 * n_S, n_S counted before removal, never negative.
        threshold = max(0.0, STANDARD_PRIORITY_WAIT - 0.5 * n_s)
        if idx_s is not None and t - queue[idx_s]['arr'] >= threshold:
            idx = idx_s
        elif idx_p is not None:
            idx = idx_p
        else:
            idx = idx_s
        cust = queue.pop(idx)
        start_service(cust, a, t)

    def process_arrival(t, cls, cid):
        cust = {'id': cid, 'arr': t, 'cls': cls}
        if record:
            events.append((t, 'arrive', cid, None, cls))
        for a in range(N_AGENTS):
            if agents[a] is None:
                start_service(cust, a, t)
                return
        queue.append(cust)

    # ------------------------------------------------------------------
    # Main loop. At one time t: departures (increasing agent number) first,
    # then arrivals one at a time (Premium before Standard).
    # ------------------------------------------------------------------
    arr_i = 0
    n_arr = len(arrivals)
    inf = float('inf')
    while True:
        best_a = None
        best_dep = inf
        for a in range(N_AGENTS):
            if agents[a] is not None and agents[a]['dep'] < best_dep:
                best_dep = agents[a]['dep']
                best_a = a
        next_arr_t = arrivals[arr_i][0] if arr_i < n_arr else inf

        if best_a is not None and best_dep < t_stop and best_dep <= next_arr_t:
            process_departure(best_a, best_dep)
        elif arr_i < n_arr and next_arr_t < t_stop:
            t, cls, cid = arrivals[arr_i]
            arr_i += 1
            process_arrival(t, cls, cid)
        else:
            break

    y1 = _nan_mean(sum_wait['P'], n_start['P'])
    y2 = _nan_mean(sum_wait['S'], n_start['S'])
    out = {'y': (y1, y2)}

    if record:
        servers_out = []
        server_ids_out = []
        for a in range(N_AGENTS):
            cust = agents[a]
            if cust is None:
                servers_out.append(None)
                server_ids_out.append(None)
            else:
                servers_out.append({
                    'arr': cust['arr'],
                    'cls': cust['cls'],
                    'elapsed': t_stop - cust['svc_start'],
                    'total': cust['total'],
                })
                server_ids_out.append(cust['id'])
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': servers_out,
            'ids': {
                'queue': [c['id'] for c in queue],
                'servers': server_ids_out,
            },
        }
    return out
