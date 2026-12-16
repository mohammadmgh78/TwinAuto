"""Discrete-event simulator of the call centre (see CLAUDE.md, System description).

Entry point: simulate_period(state, period, fixed, rng, params=None,
                             t_start=0.0, t_stop=30.0, record=False)
"""

import json
import math
import os

from scipy.special import ndtr, ndtri  # standard normal cdf and quantile

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')
with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

N_AGENTS = 3
STANDARD_WAIT_LIMIT = 5.0  # minutes (rule 3a), reduced by 0.5 per Standard customer in queue
_INF = math.inf


def _choose(queue, t):
    """Rule 3: choose the next customer for an agent that becomes idle at time t.
    Removes and returns the chosen customer, or None if the queue is empty."""
    # S*: earliest-arrived Standard customer in the queue (queue is in arrival order)
    s_idx = None
    n_s = 0  # nS: number of Standard customers in the queue at time t, including S*
    for i, c in enumerate(queue):
        if c['cls'] == 'S':
            n_s += 1
            if s_idx is None:
                s_idx = i
    # 3a
    if s_idx is not None and t - queue[s_idx]['arr'] >= STANDARD_WAIT_LIMIT - 0.5 * n_s:
        return queue.pop(s_idx)
    # 3b
    for i, c in enumerate(queue):
        if c['cls'] == 'P':
            return queue.pop(i)
    # 3c
    if s_idx is not None:
        return queue.pop(s_idx)
    return None


def _poisson_times(rng, lam, t_start, t_stop):
    """Arrival times of a Poisson process with rate lam (per minute) in [t_start, t_stop)."""
    times = []
    if lam <= 0:
        return times
    t = t_start
    while True:
        t += rng.exponential(1.0 / lam)
        if t >= t_stop:
            break
        times.append(t)
    return times


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2)}, plus 'events' and 'state' when record=True.
    See CLAUDE.md, Interface, for the meaning of every argument.
    """
    p = _DEFAULT_PARAMS if params is None else params
    mu_ln = float(p['mu_ln'])
    sigma_ln = float(p['sigma_ln'])
    lam_p = float(p['lambda_P'][period])
    lam_s = float(p['lambda_S'][period])

    fixed = fixed or {}
    t_start = float(t_start)
    t_stop = float(t_stop)
    fa_p = fixed.get('arrivals_premium')
    fa_s = fixed.get('arrivals_standard')

    # ---------- arrivals: list of (time, cls, customer_id), in processing order ----------
    arrivals = []
    if fa_p is not None and fa_s is not None:
        # Both fixed: id = position among all arrivals of the period (P first on ties).
        full = sorted([(float(t), 0, 'P') for t in fa_p] + [(float(t), 1, 'S') for t in fa_s],
                      key=lambda z: (z[0], z[1]))
        for pos, (t, _, cls) in enumerate(full):
            if t_start <= t < t_stop:
                arrivals.append((t, 0 if cls == 'P' else 1, cls, pos))
    else:
        # Some arrivals simulated: ids run 0, 1, 2, ... from t_start on, in time order.
        if fa_p is not None:
            p_times = [float(t) for t in fa_p if t_start <= float(t) < t_stop]
        else:
            p_times = _poisson_times(rng, lam_p, t_start, t_stop)
        if fa_s is not None:
            s_times = [float(t) for t in fa_s if t_start <= float(t) < t_stop]
        else:
            s_times = _poisson_times(rng, lam_s, t_start, t_stop)
        merged = sorted([(t, 0, 'P') for t in p_times] + [(t, 1, 'S') for t in s_times],
                        key=lambda z: (z[0], z[1]))
        for i, (t, rank, cls) in enumerate(merged):
            arrivals.append((t, rank, cls, i))
    # arrivals is already sorted by (time, rank) in both branches
    arr_idx = 0

    # ---------- fixed service requirements ----------
    svc_list = fixed.get('service')
    svc_fixed = [float(x) for x in svc_list] if svc_list is not None else []
    svc_pos = 0

    def draw_service():
        nonlocal svc_pos
        if svc_pos < len(svc_fixed):
            v = svc_fixed[svc_pos]
            svc_pos += 1
            return v
        # full requirement: lognormal(mu_ln, sigma_ln)
        return math.exp(mu_ln + sigma_ln * rng.standard_normal())

    # ---------- initial state ----------
    st_ids = state.get('ids') or {}
    q_ids_in = st_ids.get('queue')
    s_ids_in = st_ids.get('servers')

    queue = []
    for k, c in enumerate(state.get('queue') or []):
        if q_ids_in is not None and k < len(q_ids_in) and q_ids_in[k] is not None:
            cid = q_ids_in[k]
        else:
            cid = -(k + 1)
        queue.append({'id': cid, 'arr': float(c['arr']), 'cls': c['cls']})

    agents = [None] * N_AGENTS  # each: {'id','arr','cls','start','dep','total'} or None
    servers_in = state.get('servers') or [None] * N_AGENTS
    for k in range(N_AGENTS):
        s = servers_in[k]
        if s is None:
            continue
        if s_ids_in is not None and k < len(s_ids_in) and s_ids_in[k] is not None:
            cid = s_ids_in[k]
        else:
            cid = -100 - k
        e = float(s['elapsed'])
        total = s.get('total')
        if total is None:
            # full requirement X ~ lognormal conditioned on X > e, via one uniform U (input model 4)
            F = float(ndtr((math.log(e) - mu_ln) / sigma_ln)) if e > 0 else 0.0
            U = rng.random()
            q = F + U * (1.0 - F)
            q = min(max(q, 1e-16), 1.0 - 1e-16)  # guard the quantile against 0 / 1
            X = math.exp(mu_ln + sigma_ln * float(ndtri(q)))
            total = max(X, e)
            rem = total - e
        else:
            total = float(total)
            rem = total - e
        rem = max(rem, 0.0)
        agents[k] = {
            'id': cid,
            'arr': float(s['arr']),
            'cls': s['cls'],
            'start': t_start - e,
            'dep': t_start + rem,
            'total': total,
        }

    # ---------- simulation ----------
    events = [] if record else None
    waits = {'P': [], 'S': []}

    def start_service(agent_no, cust, t):
        """Start cust on agent_no (1-based) at time t."""
        s = draw_service()
        agents[agent_no - 1] = {
            'id': cust['id'],
            'arr': cust['arr'],
            'cls': cust['cls'],
            'start': t,
            'dep': t + s,
            'total': s,
        }
        waits[cust['cls']].append(t - cust['arr'])
        if record:
            events.append((t, 'start', cust['id'], agent_no, cust['cls']))

    while True:
        next_dep = _INF
        for k in range(N_AGENTS):
            a = agents[k]
            if a is not None and a['dep'] < next_dep:
                next_dep = a['dep']
        next_arr = arrivals[arr_idx][0] if arr_idx < len(arrivals) else _INF

        if next_dep == _INF and next_arr == _INF:
            break

        if next_dep <= next_arr:
            # Departures are processed before arrivals at the same instant (rule 5).
            t = next_dep
            if t >= t_stop:
                break
            # Departure of the lowest-numbered agent due at t.
            k = min(k for k in range(N_AGENTS)
                    if agents[k] is not None and agents[k]['dep'] == t)
            a = agents[k]
            agents[k] = None
            if record:
                events.append((t, 'depart', a['id'], k + 1, a['cls']))
            # Rule 3: the now-idle agent chooses from the queue.
            if queue:
                c = _choose(queue, t)
                if c is not None:
                    start_service(k + 1, c, t)
        else:
            t = next_arr
            if t >= t_stop:
                break
            _, _, cls, cid = arrivals[arr_idx]
            arr_idx += 1
            cust = {'id': cid, 'arr': t, 'cls': cls}
            if record:
                events.append((t, 'arrive', cid, None, cls))
            # Rule 1: lowest-numbered idle agent, otherwise join the queue.
            idle = None
            for k in range(N_AGENTS):
                if agents[k] is None:
                    idle = k
                    break
            if idle is not None:
                start_service(idle + 1, cust, t)
            else:
                queue.append(cust)

    def _mean(xs):
        return float(sum(xs) / len(xs)) if xs else float('nan')

    result = {'y': (_mean(waits['P']), _mean(waits['S']))}

    if record:
        servers_out = []
        s_ids_out = []
        for k in range(N_AGENTS):
            a = agents[k]
            if a is None:
                servers_out.append(None)
                s_ids_out.append(None)
            else:
                servers_out.append({
                    'arr': a['arr'],
                    'cls': a['cls'],
                    'elapsed': t_stop - a['start'],
                    'total': a['total'],
                })
                s_ids_out.append(a['id'])
        result['events'] = events
        result['state'] = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': servers_out,
            'ids': {'queue': [c['id'] for c in queue], 'servers': s_ids_out},
        }
    return result
