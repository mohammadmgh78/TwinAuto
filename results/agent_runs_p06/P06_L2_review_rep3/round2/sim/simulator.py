"""Discrete-event simulator of the call centre.

Implements the System description in CLAUDE.md exactly:
  - 3 agents, one unbounded queue, Premium (P) and Standard (S) customers;
  - agent choice when free: S* (earliest-arrived Standard) if
    (t - arr(S*)) + N_S/2 >= 5, else earliest-arrived Premium, else S*;
  - non-preemptive service; requirements lognormal, fixed at service start;
  - at one instant: departures (agent 1, 2, 3) before arrivals (P before S).
"""
import json
import math
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _fh:
    _DEFAULT_PARAMS = json.load(_fh)

_INF = math.inf
_N_AGENTS = 3
_OVERRIDE_THRESHOLD = 5.0  # minutes, applied to (t - arr(S*)) + N_S / 2


def _lognormal(rng, m, s):
    """Unconditional lognormal draw: ln X ~ N(m, s^2)."""
    return math.exp(m + s * rng.standard_normal())


def _lognormal_above(rng, m, s, e):
    """Draw X ~ lognormal(m, s) conditioned on X > e (exact).

    Works on Z = ln X ~ N(0, 1)-standardised, a = (ln e - m) / s, and draws Z > a.
    For a < 0 plain rejection from N(0,1) is efficient (P(Z > a) >= 1/2).
    For a >= 0 uses the optimal exponential-proposal rejection sampler
    (Robert, 1995) for the normal tail.
    """
    if e <= 0:
        return _lognormal(rng, m, s)
    a = (math.log(e) - m) / s
    if a < 0:
        while True:
            z = rng.standard_normal()
            if z > a:
                break
    else:
        alpha = (a + math.sqrt(a * a + 4.0)) / 2.0
        while True:
            z = a + rng.exponential(1.0 / alpha)
            if rng.uniform() <= math.exp(-0.5 * (z - alpha) ** 2):
                break
    return math.exp(m + s * z)


def _poisson_times(rng, rate, t0, t1):
    """Arrival times of a homogeneous Poisson process of `rate` in [t0, t1)."""
    out = []
    if rate <= 0:
        return out
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        out.append(t)
    return out


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2)}, plus 'events' and 'state' when record=True.
    See CLAUDE.md, Interface, for the argument formats.
    """
    prm = _DEFAULT_PARAMS if params is None else params
    m_ln = float(prm['m'])
    s_ln = float(prm['s'])
    rate = {'P': float(prm['lambda_P'][period]), 'S': float(prm['lambda_S'][period])}
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fix_arr = {'P': fixed.get('arrivals_premium'), 'S': fixed.get('arrivals_standard')}
    fix_svc = fixed.get('service')

    # ----- customer ids --------------------------------------------------
    ids = state.get('ids') or {}
    q_in = state['queue']
    if ids.get('queue') is not None:
        q_ids = list(ids['queue'])
    else:
        q_ids = [-(k + 1) for k in range(len(q_in))]
    if ids.get('servers') is not None:
        s_ids = list(ids['servers'])
    else:
        s_ids = [(-100 - i) if state['servers'][i] is not None else None
                 for i in range(_N_AGENTS)]

    # ----- arrivals inside [t_start, t_stop): list of (time, cls, id) ----
    if fix_arr['P'] is not None and fix_arr['S'] is not None:
        # Both given: id = position among ALL arrivals of the period.
        merged = []
        for rank, cls in ((0, 'P'), (1, 'S')):
            for k, t in enumerate(sorted(float(x) for x in fix_arr[cls])):
                merged.append((t, rank, k, cls))
        merged.sort()
        arrivals = [(t, cls, pos) for pos, (t, _r, _k, cls) in enumerate(merged)
                    if t_start <= t < t_stop]
    else:
        # At least one type simulated: arrivals from t_start on numbered 0, 1, ...
        raw = []
        for rank, cls in ((0, 'P'), (1, 'S')):
            if fix_arr[cls] is not None:
                times = sorted(float(x) for x in fix_arr[cls]
                               if t_start <= float(x) < t_stop)
            else:
                times = _poisson_times(rng, rate[cls], t_start, t_stop)
            raw.extend((t, rank, cls) for t in times)
        raw.sort(key=lambda x: (x[0], x[1]))
        arrivals = [(t, cls, k) for k, (t, _r, cls) in enumerate(raw)]

    # ----- initial state --------------------------------------------------
    servers = [None] * _N_AGENTS
    for i in range(_N_AGENTS):
        s = state['servers'][i]
        if s is None:
            continue
        e = float(s['elapsed'])
        origin = t_start - e          # elapsed(T) = T - origin
        if s.get('total') is not None:
            total = float(s['total'])
        else:
            # requirement X drawn from lognormal given X > e; remaining = X - e
            total = _lognormal_above(rng, m_ln, s_ln, e)
        dep = max(origin + total, t_start)
        servers[i] = {'arr': float(s['arr']), 'cls': s['cls'], 'id': s_ids[i],
                      'origin': origin, 'total': total, 'dep': dep}

    queue = [{'arr': float(c['arr']), 'cls': c['cls'], 'id': q_ids[k]}
             for k, c in enumerate(q_in)]

    # ----- helpers --------------------------------------------------------
    events = [] if record else None
    waits = {'P': [], 'S': []}
    svc_pos = [0]

    def next_requirement():
        if fix_svc is not None and svc_pos[0] < len(fix_svc):
            v = float(fix_svc[svc_pos[0]])
            svc_pos[0] += 1
            return v
        return _lognormal(rng, m_ln, s_ln)

    def start_service(cust, agent_idx, t):
        req = next_requirement()
        servers[agent_idx] = {'arr': cust['arr'], 'cls': cust['cls'], 'id': cust['id'],
                              'origin': t, 'total': req, 'dep': t + req}
        if events is not None:
            events.append((t, 'start', cust['id'], agent_idx + 1, cust['cls']))
        if t_start <= t < t_stop:
            waits[cust['cls']].append(t - cust['arr'])

    def take_from_queue(t):
        """Choice of next customer when an agent becomes free at time t."""
        s_idx = next((k for k, c in enumerate(queue) if c['cls'] == 'S'), None)
        if s_idx is not None:
            n_s = sum(1 for c in queue if c['cls'] == 'S')   # N_S, S* included
            if (t - queue[s_idx]['arr']) + n_s / 2.0 >= _OVERRIDE_THRESHOLD:
                return queue.pop(s_idx)
        p_idx = next((k for k, c in enumerate(queue) if c['cls'] == 'P'), None)
        if p_idx is not None:
            return queue.pop(p_idx)
        # no Premium waiting: S* (queue is non-empty, so S* exists here)
        return queue.pop(s_idx)

    # ----- event loop -----------------------------------------------------
    ai = 0
    n_arr = len(arrivals)
    while True:
        dep_t, dep_i = _INF, None
        for i in range(_N_AGENTS):          # strict '<' -> lowest agent wins ties
            s = servers[i]
            if s is not None and s['dep'] < dep_t:
                dep_t, dep_i = s['dep'], i
        arr_t = arrivals[ai][0] if ai < n_arr else _INF

        if dep_t <= arr_t:                  # departures before arrivals at same instant
            t = dep_t
            if dep_i is None or t >= t_stop:
                break
            s = servers[dep_i]
            servers[dep_i] = None
            if events is not None:
                events.append((t, 'depart', s['id'], dep_i + 1, s['cls']))
            if queue:
                cust = take_from_queue(t)
                start_service(cust, dep_i, t)
        else:
            t = arr_t
            if t >= t_stop:
                break
            _, cls, cid = arrivals[ai]
            ai += 1
            if events is not None:
                events.append((t, 'arrive', cid, None, cls))
            cust = {'arr': t, 'cls': cls, 'id': cid}
            idle = next((i for i in range(_N_AGENTS) if servers[i] is None), None)
            if idle is not None:
                start_service(cust, idle, t)
            else:
                queue.append(cust)

    # ----- outputs --------------------------------------------------------
    def mean_or_nan(xs):
        return sum(xs) / len(xs) if xs else float('nan')

    y1 = mean_or_nan(waits['P'])
    y2 = mean_or_nan(waits['S'])
    out = {'y': (y1, y2)}

    if record:
        st_servers = []
        for s in servers:
            if s is None:
                st_servers.append(None)
            else:
                st_servers.append({'arr': s['arr'], 'cls': s['cls'],
                                   'elapsed': t_stop - s['origin'],
                                   'total': s['total']})
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': st_servers,
            'ids': {'queue': [c['id'] for c in queue],
                    'servers': [s['id'] if s is not None else None for s in servers]},
        }
    return out
