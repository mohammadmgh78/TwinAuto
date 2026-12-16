"""Discrete-event simulator of the call centre (CLAUDE.md, System description).

Three agents, one unlimited queue, Premium (P) and Standard (S) customers.
Logic follows the System description exactly; see the comments at each rule.
"""

import json
import math
import os

from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')

with open(_PARAMS_PATH, encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

PERIOD_MINUTES = 30.0
N_PERIODS = 16
N_AGENTS = 3


def _p_take_standard(w):
    """p(w): probability that S* is taken in Case C, w = waiting time of S* (minutes).

    Intervals include the lower bound and exclude the upper bound.
    """
    if w < 2.5:
        return 0.0
    if w < 3.0:
        return 0.05
    if w < 3.25:
        return 0.09
    if w < 3.5:
        return 0.16
    if w < 3.75:
        return 0.60
    if w < 4.0:
        return 0.52
    if w < 4.5:
        return 0.84     # 4.0 <= w < 4.25 and 4.25 <= w < 4.5 both give 0.84
    return 1.0


def _service_draw(rng, m, s):
    """Unconditional service requirement: lognormal(m, s)."""
    return float(rng.lognormal(mean=m, sigma=s))


def _service_draw_given_exceeds(rng, m, s, e):
    """Total requirement X drawn from the lognormal conditioned on X > e.

    F = lognormal CDF; U ~ Uniform(F(e), 1); total = F^-1(U).
    """
    if e > 0:
        f_e = float(ndtr((math.log(e) - m) / s))
    else:
        f_e = 0.0
    u = float(rng.uniform(f_e, 1.0))
    u = min(max(u, 1e-300), 1.0 - 1e-16)   # guard the endpoints of ndtri
    return math.exp(m + s * float(ndtri(u)))


class _ArrivalStream:
    """Arrivals of one customer type.

    Either fixed (a list of (time, id) pairs, id may be None) or simulated as a
    Poisson process whose gap rate is the rate of the period in which the gap starts.
    """

    def __init__(self, cls, rate_table, period, rng, t_start, fixed=None):
        self.cls = cls
        self._rate_table = rate_table
        self._period = period
        self._rng = rng
        self._fixed = fixed
        self._i = 0
        self._next = None
        if fixed is None:
            self._next = self._draw_after(t_start)

    def _rate_at(self, t):
        p = self._period + int(math.floor(t / PERIOD_MINUTES))
        if not 0 <= p < N_PERIODS:
            raise ValueError(f'gap starts in period {p}, outside 0..{N_PERIODS - 1}')
        return self._rate_table[p]

    def _draw_after(self, t):
        rate = self._rate_at(t)
        if rate <= 0.0:
            return None
        return t + self._rng.exponential(1.0 / rate)

    def peek(self):
        if self._fixed is not None:
            return self._fixed[self._i][0] if self._i < len(self._fixed) else None
        return self._next

    def pop(self):
        """Return (time, id) of the next arrival and advance. id is None if simulated."""
        if self._fixed is not None:
            t, cid = self._fixed[self._i]
            self._i += 1
            return t, cid
        t = self._next
        self._next = self._draw_after(t)
        return t, None


def _mean(xs):
    return float(sum(xs) / len(xs)) if xs else float('nan')


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    period = int(period)
    if not 0 <= period < N_PERIODS:
        raise ValueError(f'period must be 0..{N_PERIODS - 1}')
    t_start = float(t_start)
    t_stop = float(t_stop)
    if t_stop < t_start:
        raise ValueError('t_stop must be >= t_start')
    fixed = fixed or {}

    rates = {c: [float(x) for x in params['arrival_rate'][c]] for c in ('P', 'S')}
    svc_m = float(params['service']['m'])
    svc_s = float(params['service']['s'])
    fix_p = fixed.get('arrivals_premium')
    fix_s = fixed.get('arrivals_standard')
    fix_service = fixed.get('service')
    both_fixed = fix_p is not None and fix_s is not None

    # Agents and queue. Each in-service record stores 'start' = time service began
    # (for customers in the initial state: t_start - elapsed), so that elapsed = t - start.
    servers = [None] * N_AGENTS
    queue = []
    ids = state.get('ids') or {}
    q_ids = ids.get('queue')
    s_ids = ids.get('servers')

    for k, c in enumerate(state.get('queue') or []):
        cid = q_ids[k] if q_ids is not None else -(k + 1)
        queue.append({'arr': float(c['arr']), 'cls': c['cls'], 'id': int(cid)})

    for i in range(N_AGENTS):
        s = (state.get('servers') or [None] * N_AGENTS)[i]
        if s is None:
            continue
        cid = s_ids[i] if s_ids is not None else -100 - i
        elapsed = float(s['elapsed'])
        total = s.get('total')
        if total is not None:
            total = float(total)
            end = t_start + max(total - elapsed, 0.0)
        else:
            # Still in service at t_start, so X > elapsed: draw X given X > e.
            total = _service_draw_given_exceeds(rng, svc_m, svc_s, elapsed)
            end = t_start + max(total - elapsed, 0.0)
        servers[i] = {'arr': float(s['arr']), 'cls': s['cls'], 'id': int(cid),
                      'start': t_start - elapsed, 'total': total, 'end': end}

    # Arrival streams.
    if both_fixed:
        # Ids are positions among all arrivals of the period (ties: P before S).
        merged = []
        for rank, cls, lst in ((0, 'P', fix_p), (1, 'S', fix_s)):
            for i, t in enumerate(lst):
                merged.append((float(t), rank, i, cls))
        merged.sort(key=lambda x: (x[0], x[1], x[2]))
        per_cls = {'P': [], 'S': []}
        for pos, (t, _rank, _i, cls) in enumerate(merged):
            if t >= t_start:
                per_cls[cls].append((t, pos))
        streams = {c: _ArrivalStream(c, rates[c], period, rng, t_start, fixed=per_cls[c])
                   for c in ('P', 'S')}
    else:
        streams = {}
        for cls, lst in (('P', fix_p), ('S', fix_s)):
            if lst is None:
                streams[cls] = _ArrivalStream(cls, rates[cls], period, rng, t_start)
            else:
                fl = sorted(float(t) for t in lst if float(t) >= t_start)
                streams[cls] = _ArrivalStream(cls, rates[cls], period, rng, t_start,
                                              fixed=[(t, None) for t in fl])

    events = []
    waits = {'P': [], 'S': []}
    counter = [0]          # arrival ids when not both fixed (numbered from t_start on)
    n_starts = [0]         # index into fixed service list

    def start(agent, cust, t):
        """Begin service of cust at time t with agent (0-based)."""
        if fix_service is not None and n_starts[0] < len(fix_service):
            req = float(fix_service[n_starts[0]])
        else:
            req = _service_draw(rng, svc_m, svc_s)
        n_starts[0] += 1
        servers[agent] = {'arr': cust['arr'], 'cls': cust['cls'], 'id': cust['id'],
                          'start': t, 'total': req, 'end': t + req}
        waits[cust['cls']].append(t - cust['arr'])
        if record:
            events.append((t, 'start', cust['id'], agent + 1, cust['cls']))

    def arrive(t, cls, cid):
        if cid is None:
            cid = counter[0]
            counter[0] += 1
        if record:
            events.append((t, 'arrive', cid, None, cls))
        cust = {'arr': t, 'cls': cls, 'id': cid}
        free = next((i for i in range(N_AGENTS) if servers[i] is None), None)
        if free is None:
            queue.append(cust)            # joins end of queue
        else:
            start(free, cust, t)          # lowest-numbered free agent

    def choose(t):
        """Completion rule: index in queue of the customer the freed agent takes."""
        # Queue is in arrival order, so the first match is the earliest arrival.
        s_idx = next((k for k, c in enumerate(queue) if c['cls'] == 'S'), None)  # S*
        p_idx = next((k for k, c in enumerate(queue) if c['cls'] == 'P'), None)  # P*
        if p_idx is None:                 # Case A: no Premium waiting
            return s_idx
        if s_idx is None:                 # Case B: no Standard waiting
            return p_idx
        # Case C: both waiting. One uniform draw; take S* if U < p(w).
        w = t - queue[s_idx]['arr']
        u = float(rng.random())
        return s_idx if u < _p_take_standard(w) else p_idx

    def complete(agent, t):
        s = servers[agent]
        servers[agent] = None
        if record:
            events.append((t, 'depart', s['id'], agent + 1, s['cls']))
        if queue:
            cust = queue.pop(choose(t))
            start(agent, cust, t)

    # Main loop: completions before arrivals at the same instant.
    while True:
        comp = None
        for i in range(N_AGENTS):
            s = servers[i]
            if s is not None and (comp is None or s['end'] < comp[0]):
                comp = (s['end'], i)      # strict <: lower agent number wins ties
        arr = None
        for cls in ('P', 'S'):            # P first, so it wins ties
            t = streams[cls].peek()
            if t is not None and (arr is None or t < arr[0]):
                arr = (t, cls)

        if comp is not None and (arr is None or comp[0] <= arr[0]):
            t, i = comp
            if t >= t_stop:
                break
            complete(i, t)
        elif arr is not None:
            t, cls = arr
            if t >= t_stop:
                break
            t_pop, cid = streams[cls].pop()
            arrive(t_pop, cls, cid)
        else:
            break

    y1 = _mean(waits['P'])
    y2 = _mean(waits['S'])
    out = {'y': (y1, y2)}

    if record:
        out['events'] = events
        out['state'] = {
            'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in queue],
            'servers': [None if s is None else
                        {'arr': s['arr'], 'cls': s['cls'],
                         'elapsed': t_stop - s['start'], 'total': s['total']}
                        for s in servers],
            'ids': {'queue': [c['id'] for c in queue],
                    'servers': [None if s is None else s['id'] for s in servers]},
        }
    return out
