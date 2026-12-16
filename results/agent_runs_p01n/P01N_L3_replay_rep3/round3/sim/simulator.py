"""Discrete-event simulator of the help desk (CLAUDE.md, System description).

Two servers (1 and 2), one FCFS queue, capacity 8 in system (waiting + in service).
Server 1 starts when free and >= 1 customer waits; Server 2 starts when free and
>= 3 customers wait. Start rules are applied after each completion and after each
admitted arrival, Server 1 first, then Server 2.
"""
import json
import math
import os
from collections import deque

from scipy.special import ndtr, ndtri  # standard normal CDF and its inverse

CAPACITY = 8            # max customers in system (waiting + in service)
S2_MIN_WAITING = 3      # Server 2 starts only if at least this many are waiting
PERIOD_LENGTH = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')


def _load_default_params():
    """Load sim/params.json once at import. None if it does not exist yet."""
    try:
        with open(_PARAMS_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return None


_DEFAULT_PARAMS = _load_default_params()


def _resolve_params(params):
    if params is None:
        if _DEFAULT_PARAMS is None:
            raise RuntimeError(f'{_PARAMS_PATH} not found; run sim/fit.py first')
        return _DEFAULT_PARAMS
    return params


def _draw_lognormal(rng, m, s):
    """Full service requirement S = exp(m + s*Z), fresh standard normal Z."""
    return math.exp(m + s * rng.standard_normal())


def _draw_remaining_lognormal(rng, m, s, e):
    """Full requirement S of a customer already served e, given S >= e.

    F is the lognormal CDF(m, s). U ~ Uniform[F(e), 1), S = F^-1(U), so S >= e.
    Returns S (the caller takes R = S - e).
    """
    if e > 0.0:
        F = float(ndtr((math.log(e) - m) / s))
    else:
        F = 0.0
    U = F + (1.0 - F) * rng.random()          # in [F, 1)
    if U >= 1.0:                              # guard against rounding to 1.0
        U = math.nextafter(1.0, 0.0)
    S = math.exp(m + s * float(ndtri(U)))
    return max(S, e)                          # guard against rounding below e


class _Job:
    """A customer in service.

    The customer has received `elapsed0` service at `start_time`, so at time t
    its elapsed service is elapsed0 + (t - start_time). It completes at `completion`.
    """
    __slots__ = ('cid', 'arr', 'elapsed0', 'start_time', 'total', 'completion')

    def __init__(self, cid, arr, elapsed0, start_time, total, completion):
        self.cid = cid
        self.arr = arr
        self.elapsed0 = elapsed0
        self.start_time = start_time
        self.total = total
        self.completion = completion


class _Sim:
    def __init__(self, m, s, rng, fixed_service, record):
        self.m = m
        self.s = s
        self.rng = rng
        self.fixed_service = fixed_service   # list or None
        self.fixed_pos = 0
        self.record = record
        self.events = []
        self.queue = deque()                 # (cid, arr), front first
        self.srv = [None, None]              # _Job or None for Server 1, Server 2
        self.y1_sum = 0.0
        self.n_depart = 0
        self.n_balk = 0
        self.busy2 = 0.0                     # Server 2 busy time within window

    # ----- helpers -------------------------------------------------------
    def _log(self, t, event, cid, server):
        if self.record:
            self.events.append((t, event, cid, server))

    def _next_requirement(self):
        """Full service requirement of a customer starting service now."""
        if self.fixed_service is not None and self.fixed_pos < len(self.fixed_service):
            v = float(self.fixed_service[self.fixed_pos])
            self.fixed_pos += 1
            return v
        return _draw_lognormal(self.rng, self.m, self.s)

    def _start(self, k, t):
        cid, arr = self.queue.popleft()
        total = self._next_requirement()
        self.srv[k] = _Job(cid, arr, 0.0, t, total, t + total)
        self._log(t, 'start', cid, k + 1)

    def _apply_rules(self, t):
        # Server 1 first.
        if self.srv[0] is None and len(self.queue) >= 1:
            self._start(0, t)
        # Server 2 next; queue length is evaluated after Server 1's start.
        if self.srv[1] is None and len(self.queue) >= S2_MIN_WAITING:
            self._start(1, t)

    def _complete(self, k, t):
        job = self.srv[k]
        self.srv[k] = None
        self.y1_sum += t - job.arr
        self.n_depart += 1
        if k == 1:
            self.busy2 += t - job.start_time
        self._log(t, 'depart', job.cid, k + 1)
        self._apply_rules(t)

    def _arrive(self, cid, t):
        in_system = len(self.queue) + (self.srv[0] is not None) + (self.srv[1] is not None)
        if in_system < CAPACITY:
            self.queue.append((cid, t))
            self._log(t, 'arrive', cid, None)
            self._apply_rules(t)
        else:
            self.n_balk += 1
            self._log(t, 'balk', cid, None)

    # ----- main loop -----------------------------------------------------
    def run(self, arrivals, t_start, t_stop):
        """arrivals: sorted list of (time, cid) with t_start <= time (may be >= t_stop)."""
        if t_start < t_stop:
            # Start rules are checked at the start time, before its events.
            self._apply_rules(t_start)

        ai = 0
        n_arr = len(arrivals)
        inf = math.inf
        while True:
            # Earliest completion; ties go to the lower-numbered server.
            tc, kc = inf, None
            for k in (0, 1):
                job = self.srv[k]
                if job is not None and job.completion < tc:
                    tc, kc = job.completion, k
            ta = arrivals[ai][0] if ai < n_arr else inf

            t_next = min(tc, ta)
            if t_next >= t_stop or t_next == inf:
                break

            # Completions at time t are processed before arrivals at time t.
            if tc <= ta:
                self._complete(kc, tc)
            else:
                _, cid = arrivals[ai]
                ai += 1
                self._arrive(cid, ta)

        # Server 2 busy time for a job still in service at t_stop.
        job2 = self.srv[1]
        if job2 is not None:
            self.busy2 += max(0.0, min(job2.completion, t_stop) - job2.start_time)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    See CLAUDE.md for the full specification.
    """
    p = _resolve_params(params)
    period = int(period)
    if not 0 <= period <= 15:
        raise ValueError(f'period {period} out of range 0..15')
    lam = float(p[f'lambda_{period}'])
    m = float(p['m'])
    s = float(p['s'])

    t_start = float(t_start)
    t_stop = float(t_stop)
    if t_stop < t_start:
        raise ValueError('t_stop must be >= t_start')

    fixed = fixed or {}
    fixed_arrivals = fixed.get('arrivals')
    fixed_service = fixed.get('service')

    # ----- arrivals ------------------------------------------------------
    if fixed_arrivals is not None:
        # Customer id = position in the whole-period list; skip those before t_start.
        pairs = [(float(t), i) for i, t in enumerate(fixed_arrivals)
                 if t_start <= float(t) < t_stop]
        pairs.sort()
    else:
        # Poisson process with rate lam from t_start; ids 0, 1, 2, ... from t_start.
        pairs = []
        if lam > 0.0:
            t = t_start
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= t_stop:
                    break
                pairs.append((t, len(pairs)))

    sim = _Sim(m, s, rng, fixed_service, record)

    # ----- initial state -------------------------------------------------
    st_queue = state.get('queue') or []
    st_servers = state.get('servers') or [None, None]
    ids = state.get('ids')
    if ids is not None:
        q_ids = list(ids['queue'])
        s_ids = list(ids['servers'])
    else:
        q_ids = [-(i + 1) for i in range(len(st_queue))]
        s_ids = [-100, -101]

    for i, a in enumerate(st_queue):
        sim.queue.append((q_ids[i], float(a)))

    # Server 1 is handled before Server 2 when drawing remaining service times.
    for k in (0, 1):
        srv_state = st_servers[k]
        if srv_state is None:
            continue
        e = float(srv_state['elapsed'])
        arr = float(srv_state['arr'])
        if srv_state.get('total') is None:
            # Remaining service: S drawn from the lognormal given S >= e; R = S - e.
            total = _draw_remaining_lognormal(rng, m, s, e)
            R = total - e
            completion = t_start + R
        else:
            total = float(srv_state['total'])
            completion = t_start + max(0.0, total - e)
        sim.srv[k] = _Job(s_ids[k], arr, e, t_start, total, completion)

    # ----- run -----------------------------------------------------------
    sim.run(pairs, t_start, t_stop)

    window = t_stop - t_start
    y1 = sim.y1_sum / sim.n_depart if sim.n_depart > 0 else float('nan')
    y2 = sim.busy2 / window if window > 0 else float('nan')
    out = {'y': (y1, y2), 'n_balk': sim.n_balk}

    if record:
        servers_out = []
        ids_servers = []
        for job in sim.srv:
            if job is None:
                servers_out.append(None)
                ids_servers.append(None)
            else:
                servers_out.append({
                    'arr': job.arr,
                    'elapsed': job.elapsed0 + (t_stop - job.start_time),
                    'total': job.total,
                })
                ids_servers.append(job.cid)
        out['events'] = sim.events
        out['state'] = {
            'queue': [a for _, a in sim.queue],
            'servers': servers_out,
            'ids': {'queue': [c for c, _ in sim.queue], 'servers': ids_servers},
        }
    return out
