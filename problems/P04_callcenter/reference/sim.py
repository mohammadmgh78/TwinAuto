"""P04 reference simulator: the P03c call center with hidden mechanisms the data does not record.

Ground-truth mechanisms (all on top of P03c: 3 agents, Premium/Standard, one queue):
  M1 daily cutoff: a non-callback Standard customer who has waited >= theta_day is served first;
     theta_day ~ U(3, 7), drawn once per day, never recorded.
  M2 hidden callbacks: each Standard arrival is a callback with probability P_CALLBACK. Callbacks
     are served with Premium priority (in arrival order among Premium + callbacks), but every record
     (state, events, outputs) shows them as plain Standard ('S').
  M3 reserved agent: in peak periods (RESERVE_PERIODS) Agent 3 serves only Premium customers and
     callbacks; if none is waiting it stays idle even if Standard customers wait.
  M4 long-wait calls: a customer who waited > LONG_WAIT minutes has a call LONG_MULT times longer
     than a regular draw. Recorded service durations include this.
Outputs: y1 = mean wait of Premium customers starting service in the period (nan if none),
         y2 = same for Standard customers (callbacks included, since they are recorded as Standard).

Latent information: the callback flag of customers present at a period start is not in the
recorded state, and neither is the callback flag of historical arrivals. A model of the system
must draw them (prior P_CALLBACK). History generation keeps the true flags internally.

Interface:
    simulate_period(state, period, fixed, model, rng) -> dict
model: {'rates_p', 'rates_s', 'mu', 'sigma'} + optional 'theta_day' (history generation) and
       test-harness switches 'mech': dict(cutoff='daily'|'fixed3', callbacks=bool, reserve=bool,
       long_wait=bool). Default = all true mechanisms.
Hidden flags: state entries may carry 'cb' (history generation only); if absent they are drawn.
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
LONG_WAIT, LONG_MULT = 5.0, 1.3

LOAD = 0.78  # chosen by engine/calibrate_p04.py (results/P04_calibration)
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
TRUE_MECH = {'cutoff': 'daily', 'callbacks': True, 'reserve': True, 'long_wait': True}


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
    fx_svc = fixed.get('service')
    svc_idx, n_fallback, service_used = [0], [0], []

    def draw_cb(cls, known=None):
        if cls != 'S' or not mech['callbacks']:
            return False
        return bool(known) if known is not None else bool(rng.random() < P_CALLBACK)

    def draw_service(wait):
        if fx_svc is not None and svc_idx[0] < len(fx_svc):
            v = fx_svc[svc_idx[0]]
            svc_idx[0] += 1
        else:
            if fx_svc is not None:
                n_fallback[0] += 1
            v = rng.lognormal(mu, sigma)
            if mech['long_wait'] and wait > LONG_WAIT:
                v *= LONG_MULT
        service_used.append(v)
        return v

    arr_p = list(fixed['arrivals_premium']) if fixed.get('arrivals_premium') is not None \
        else _poisson(model['rates_p'][period], rng, period_len)
    arr_s = list(fixed['arrivals_standard']) if fixed.get('arrivals_standard') is not None \
        else _poisson(model['rates_s'][period], rng, period_len)
    cb_s = fixed.get('_callbacks_standard')  # history generation only: true flags of new arrivals

    heap, seq = [], itertools.count()
    DEP, ARR = 0, 1
    log = []
    queue = [{'arr': c['arr'], 'cls': c['cls'], 'cid': -(i + 1), 'cb': draw_cb(c['cls'], c.get('cb'))}
             for i, c in enumerate(state['queue'])]
    servers = [None] * N_SERVERS
    for j, srv in enumerate(state['servers']):
        if srv is None:
            continue
        if srv.get('total') is not None:
            rem = srv['total'] - srv['elapsed']
        else:
            rem = _residual(srv['elapsed'], mu, sigma, rng)  # long-wait inflation of calls in progress ignored
        servers[j] = {'arr': srv['arr'], 'cls': srv['cls'], 'cb': srv.get('cb', False), 'cid': -(100 + j),
                      'start': 0.0, 'elapsed0': srv['elapsed'], 'total': srv['elapsed'] + rem}
        heapq.heappush(heap, (rem, DEP, next(seq), j))
    cid = itertools.count()
    for a in arr_p:
        heapq.heappush(heap, (a, ARR, next(seq), ('P', next(cid), False)))
    for i, a in enumerate(arr_s):
        heapq.heappush(heap, (a, ARR, next(seq), ('S', next(cid), draw_cb('S', None if cb_s is None else cb_s[i]))))

    waits = {'P': [], 'S': []}
    cb_used = []

    def pick(now, j):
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
                s = draw_service(w)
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
            queue.append({'arr': now, 'cls': cls, 'cid': c, 'cb': cb})
            cb_used.append(cb)
            log.append((now, 'arrive', c, None, cls))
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
            'n_fallback': n_fallback[0]}


def strip_hidden(state):
    """Recorded state: callback flags removed."""
    return {'queue': [{'arr': c['arr'], 'cls': c['cls']} for c in state['queue']],
            'servers': [None if s is None else {k: v for k, v in s.items() if k != 'cb'} for s in state['servers']]}
