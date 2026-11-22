"""P05 reference simulator: P04 plus three more hidden mechanisms; no event log is given to agents.

Ground-truth mechanisms (3 agents, Premium/Standard, one queue):
  M1 daily cutoff: a non-callback Standard customer who has waited >= theta_day is served first;
     theta_day ~ U(3, 7), drawn once per day, never recorded.
  M2 hidden callbacks: each Standard arrival is a callback with probability P_CALLBACK; callbacks
     get Premium priority but every record shows them as 'S'.
  M3 reserved agent: in RESERVE_PERIODS Agent 3 serves only Premium customers and callbacks.
  M4 long-wait calls: a customer who waited > LONG_WAIT min has a call LONG_MULT times longer.
  M5 abandonment: a non-callback Standard customer hangs up if not served within an
     Exp(mean PATIENCE) patience time (memoryless, so customers already queued draw afresh).
  M6 slow agent: calls handled by Agent 3 last SLOW3 times longer.
  M7 break: Agent 2 takes no new customer in BREAK_PERIODS (finishes the current call).
Recorded service durations include M4 and M6. Outputs: y1 / y2 = mean wait of Premium / Standard
customers starting service in the period (abandoned customers excluded; nan if none).

Interface: simulate_period(state, period, fixed, model, rng) -> dict
model: {'rates_p', 'rates_s', 'mu', 'sigma'} + optional 'theta_day' and 'mech' switches:
       cutoff='daily'|'fixed3', callbacks, reserve, long_wait, abandon, slow3, brk (bools).
Hidden flags in state entries ('cb') are used when present (history generation), else drawn.
"""
import heapq
import itertools
import math

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0
N_SERVERS = 3
THETA_LO, THETA_HI = 3.0, 7.0
P_CALLBACK = 0.30
RESERVE_PERIODS = frozenset({3, 4, 5, 10, 11, 12})
LONG_WAIT, LONG_MULT = 3.0, 1.5
PATIENCE = 8.0
SLOW3 = 1.5
BREAK_PERIODS = frozenset({5, 6})

LOAD = 0.80  # chosen by engine/calibrate_p05.py (results/P05_calibration)
_BASE_P = 0.85 * 1.25 * np.array([0.15, 0.20, 0.30, 0.40, 0.45, 0.40, 0.25, 0.20,
                                   0.20, 0.30, 0.40, 0.45, 0.40, 0.30, 0.20, 0.15])
_BASE_S = 0.85 * 1.25 * np.array([0.25, 0.35, 0.50, 0.60, 0.65, 0.55, 0.40, 0.30,
                                   0.35, 0.50, 0.60, 0.65, 0.55, 0.45, 0.35, 0.25])
TRUE_RATES_P = LOAD * _BASE_P
TRUE_RATES_S = LOAD * _BASE_S
_MEAN, _CV = 3.0, 0.5
_SIGMA = math.sqrt(math.log(1 + _CV ** 2))
_MU = math.log(_MEAN) - _SIGMA ** 2 / 2
TRUE_MODEL = {'rates_p': TRUE_RATES_P, 'rates_s': TRUE_RATES_S, 'mu': _MU, 'sigma': _SIGMA}
TRUE_MECH = {'cutoff': 'daily', 'callbacks': True, 'reserve': True, 'long_wait': True,
             'abandon': True, 'slow3': True, 'brk': True}


def empty_state():
    return {'queue': [], 'servers': [None] * N_SERVERS}


def _residual(elapsed, mu, sigma, rng):
    if elapsed <= 0:
        return rng.lognormal(mu, sigma)
    lo = ndtr((math.log(elapsed) - mu) / sigma)
    u = min(lo + (1.0 - lo) * rng.random(), 1.0 - 1e-15)
    return max(math.exp(mu + sigma * ndtri(u)) - elapsed, 0.0)


def _poisson(rate, rng, T=PERIOD_LEN):
    out, t = [], 0.0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= T:
            return out
        out.append(t)


def simulate_period(state, period, fixed, model, rng, period_len=PERIOD_LEN):
    mech = dict(TRUE_MECH, **model.get('mech', {}))
    if mech['cutoff'] == 'fixed3':
        theta = 3.0
    else:
        theta = model['theta_day'] if model.get('theta_day') is not None else rng.uniform(THETA_LO, THETA_HI)
    mu, sigma = model['mu'], model['sigma']
    reserve = mech['reserve'] and period in RESERVE_PERIODS
    on_break = mech['brk'] and period in BREAK_PERIODS
    fx_svc = fixed.get('service')
    svc_idx, n_fallback, service_used = [0], [0], []

    def draw_cb(cls, known=None):
        if cls != 'S' or not mech['callbacks']:
            return False
        return bool(known) if known is not None else bool(rng.random() < P_CALLBACK)

    def draw_service(wait, j):
        if fx_svc is not None and svc_idx[0] < len(fx_svc):
            v = fx_svc[svc_idx[0]]
            svc_idx[0] += 1
        else:
            if fx_svc is not None:
                n_fallback[0] += 1
            v = rng.lognormal(mu, sigma)
            if mech['long_wait'] and wait > LONG_WAIT:
                v *= LONG_MULT
            if mech['slow3'] and j == N_SERVERS - 1:
                v *= SLOW3
        service_used.append(v)
        return v

    arr_p = list(fixed['arrivals_premium']) if fixed.get('arrivals_premium') is not None \
        else _poisson(model['rates_p'][period], rng, period_len)
    arr_s = list(fixed['arrivals_standard']) if fixed.get('arrivals_standard') is not None \
        else _poisson(model['rates_s'][period], rng, period_len)
    cb_s = fixed.get('_callbacks_standard')  # history generation only

    heap, seq = [], itertools.count()
    DEP, ARR, ABN = 0, 1, 2
    log = []
    queue = []
    for i, c in enumerate(state['queue']):
        q = {'arr': c['arr'], 'cls': c['cls'], 'cid': -(i + 1), 'cb': draw_cb(c['cls'], c.get('cb'))}
        queue.append(q)
        if mech['abandon'] and q['cls'] == 'S' and not q['cb']:
            heapq.heappush(heap, (rng.exponential(PATIENCE), ABN, next(seq), q['cid']))
    servers = [None] * N_SERVERS
    for j, srv in enumerate(state['servers']):
        if srv is None:
            continue
        if srv.get('total') is not None:
            rem = srv['total'] - srv['elapsed']
        else:  # total = mult * base, base lognormal; mult known from the agent and the customer's wait
            wait0 = -srv['elapsed'] - srv['arr']
            mult = (SLOW3 if mech['slow3'] and j == N_SERVERS - 1 else 1.0) * \
                (LONG_MULT if mech['long_wait'] and wait0 > LONG_WAIT else 1.0)
            rem = mult * _residual(srv['elapsed'] / mult, mu, sigma, rng)
        servers[j] = {'arr': srv['arr'], 'cls': srv['cls'], 'cb': srv.get('cb', False), 'cid': -(100 + j),
                      'start': 0.0, 'elapsed0': srv['elapsed'], 'total': srv['elapsed'] + rem}
        heapq.heappush(heap, (rem, DEP, next(seq), j))
    cid = itertools.count()
    for a in arr_p:
        heapq.heappush(heap, (a, ARR, next(seq), ('P', next(cid), False)))
    for i, a in enumerate(arr_s):
        heapq.heappush(heap, (a, ARR, next(seq), ('S', next(cid), draw_cb('S', None if cb_s is None else cb_s[i]))))

    waits = {'P': [], 'S': []}
    n_abandon = [0]

    def pick(now, j):
        if on_break and j == 1:
            return None
        prio = [c for c in queue if c['cls'] == 'P' or c['cb']]
        if reserve and j == N_SERVERS - 1:
            return prio[0] if prio else None
        aged = [c for c in queue if c['cls'] == 'S' and not c['cb'] and now - c['arr'] >= theta]
        if aged:
            return aged[0]
        return prio[0] if prio else queue[0]

    def try_start(now):
        for j in range(N_SERVERS):
            if servers[j] is None and queue:
                c = pick(now, j)
                if c is None:
                    continue
                queue.remove(c)
                w = now - c['arr']
                s = draw_service(w, j)
                servers[j] = {'arr': c['arr'], 'cls': c['cls'], 'cb': c['cb'], 'cid': c['cid'], 'start': now,
                              'elapsed0': 0.0, 'total': s}
                waits[c['cls']].append(w)
                heapq.heappush(heap, (now + s, DEP, next(seq), j))
                log.append((now, 'start', c['cid'], j, c['cls']))

    while heap:
        now, kind, _, payload = heapq.heappop(heap)
        if now > period_len:
            break
        if kind == ARR:
            cls, c, cb = payload
            q = {'arr': now, 'cls': cls, 'cid': c, 'cb': cb}
            queue.append(q)
            log.append((now, 'arrive', c, None, cls))
            if mech['abandon'] and cls == 'S' and not cb:
                heapq.heappush(heap, (now + rng.exponential(PATIENCE), ABN, next(seq), c))
        elif kind == ABN:
            hit = [q for q in queue if q['cid'] == payload]
            if hit:
                queue.remove(hit[0])
                n_abandon[0] += 1
                log.append((now, 'abandon', payload, None, 'S'))
            continue
        else:
            srv = servers[payload]
            log.append((now, 'depart', srv['cid'], payload, srv['cls']))
            servers[payload] = None
        try_start(now)

    end_state = {
        'queue': [{'arr': c['arr'] - period_len, 'cls': c['cls'], 'cb': c['cb']} for c in queue],
        'servers': [None if s is None else {'arr': s['arr'] - period_len, 'cls': s['cls'], 'cb': s['cb'],
                                            'elapsed': s['elapsed0'] + period_len - s['start'],
                                            'total': s['total']} for s in servers],
    }
    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2), 'end_state': end_state, 'log': log,
            'arrivals_premium': arr_p, 'arrivals_standard': arr_s, 'service_used': service_used,
            'n_fallback': n_fallback[0], 'n_abandon': n_abandon[0]}


def strip_hidden(state):
    """Recorded state: callback flags removed."""
    return {'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in state['queue']],
            'servers': [None if s is None else {k: v for k, v in s.items() if k != 'cb'} for s in state['servers']]}
