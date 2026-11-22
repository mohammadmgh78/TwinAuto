"""P03c reference simulator (P03b made busier): two-class call center with a daily-varying aging cutoff theta_day ~ U(3, 7).

Same as P02 except the promotion threshold for Standard customers:
    threshold = max(THRESH_FLOOR, theta_day - QUEUE_SLOPE * (number of Standard customers waiting))
with theta_day ~ Uniform(THETA_LO, THETA_HI), drawn once per day and never recorded.
model['theta_day'] fixes theta (history generation); if absent, theta is drawn per call, which is
what any model of the system must do because theta is unobserved.
Test-harness only: model['logic'] in {'true', 'strict', 'fixed3', 'fixed5', 'no_queue_term'}.

Interface (same shape as P01, three input processes):
    simulate_period(state, period, fixed, model, rng) -> dict

state  : {'queue': [{'arr': a, 'cls': 'P'|'S'}, ...]   # waiting customers in arrival order, a <= 0
          'servers': [None | {'arr', 'cls', 'elapsed', 'total'}] * 3}
fixed  : {'arrivals_premium': list|None, 'arrivals_standard': list|None, 'service': list|None}
         service = requirements in order of service start (any class); used when given,
         extra ones simulated if they run out. 'total' of jobs in service is used when given.
model  : {'rates_p': [16], 'rates_s': [16], 'mu': float, 'sigma': float}
         (test-harness only: 'family': 'exp' draws exponential service with the same mean)

Logic (ground truth):
  * 3 agents, one queue, non-preemptive. A free agent (lowest index first) picks:
      1. the longest-waiting Standard customer who has waited >= the current threshold, if any;
      2. otherwise the longest-waiting Premium customer;
      3. otherwise the longest-waiting Standard customer.
Outputs: y1 = mean wait of Premium customers who start service in the period (nan if none),
         y2 = same for Standard customers.
"""
import heapq
import itertools
import math

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0
N_SERVERS = 3
THETA_LO, THETA_HI = 3.0, 7.0
QUEUE_SLOPE = 0.0  # P03b: no queue term; the cutoff is just theta_day
THRESH_FLOOR = 1.0

# Tuned 2026-11-11: 85% of the first profile. Aging matters in ~25% of periods and Premium still
# waits less than Standard on average; heavier loads made Premium wait longer than Standard.
LOAD = 1.25  # P03c: chosen by engine/calibrate_p03c.py (results/P03c_calibration): fixed-3 rule rejected in all 8 configs
_BASE_P = 0.85 * np.array([0.15, 0.20, 0.30, 0.40, 0.45, 0.40, 0.25, 0.20,
                                0.20, 0.30, 0.40, 0.45, 0.40, 0.30, 0.20, 0.15])
_BASE_S = 0.85 * np.array([0.25, 0.35, 0.50, 0.60, 0.65, 0.55, 0.40, 0.30,
                                0.35, 0.50, 0.60, 0.65, 0.55, 0.45, 0.35, 0.25])
TRUE_RATES_P = LOAD * _BASE_P
TRUE_RATES_S = LOAD * _BASE_S
_MEAN, _CV = 3.0, 0.5
_SIGMA = math.sqrt(math.log(1 + _CV ** 2))
_MU = math.log(_MEAN) - _SIGMA ** 2 / 2
TRUE_MODEL = {'rates_p': TRUE_RATES_P, 'rates_s': TRUE_RATES_S, 'mu': _MU, 'sigma': _SIGMA}


def empty_state():
    return {'queue': [], 'servers': [None] * N_SERVERS}


def _draw(model, rng):
    if model.get('family') == 'exp':
        return rng.exponential(math.exp(model['mu'] + model['sigma'] ** 2 / 2))
    return rng.lognormal(model['mu'], model['sigma'])


def _residual(elapsed, model, rng):
    if model.get('family') == 'exp':
        return _draw(model, rng)
    mu, sigma = model['mu'], model['sigma']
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
    logic = model.get('logic', 'true')
    theta = model['theta_day'] if model.get('theta_day') is not None else rng.uniform(THETA_LO, THETA_HI)
    fx_svc = fixed.get('service')
    svc_idx, n_fallback, service_used = [0], [0], []

    def draw_service():
        if fx_svc is not None and svc_idx[0] < len(fx_svc):
            v = fx_svc[svc_idx[0]]
            svc_idx[0] += 1
        else:
            if fx_svc is not None:
                n_fallback[0] += 1
            v = _draw(model, rng)
        service_used.append(v)
        return v

    arr_p = list(fixed['arrivals_premium']) if fixed.get('arrivals_premium') is not None \
        else _poisson(model['rates_p'][period], rng, period_len)
    arr_s = list(fixed['arrivals_standard']) if fixed.get('arrivals_standard') is not None \
        else _poisson(model['rates_s'][period], rng, period_len)

    heap, seq = [], itertools.count()
    DEP, ARR = 0, 1
    log = []
    queue = [{'arr': c['arr'], 'cls': c['cls'], 'cid': -(i + 1)} for i, c in enumerate(state['queue'])]
    servers = [None] * N_SERVERS
    for j, srv in enumerate(state['servers']):
        if srv is None:
            continue
        rem = srv['total'] - srv['elapsed'] if srv.get('total') is not None else _residual(srv['elapsed'], model, rng)
        servers[j] = {'arr': srv['arr'], 'cls': srv['cls'], 'cid': -(100 + j), 'start': 0.0,
                      'elapsed0': srv['elapsed'], 'total': srv['elapsed'] + rem}
        heapq.heappush(heap, (rem, DEP, next(seq), j))
    cid = itertools.count()
    for a in arr_p:
        heapq.heappush(heap, (a, ARR, next(seq), ('P', next(cid))))
    for a in arr_s:
        heapq.heappush(heap, (a, ARR, next(seq), ('S', next(cid))))

    waits = {'P': [], 'S': []}
    n_promoted = [0]  # Standard served ahead of a waiting Premium because of aging

    def threshold():
        n_s = sum(c['cls'] == 'S' for c in queue)
        if logic == 'strict':
            return math.inf
        if logic == 'fixed5':
            return 5.0
        if logic == 'fixed3':
            return 3.0
        if logic == 'no_queue_term':
            return theta
        return max(THRESH_FLOOR, theta - QUEUE_SLOPE * n_s)

    def pick(now):
        thr = threshold()
        aged = [c for c in queue if c['cls'] == 'S' and now - c['arr'] >= thr]
        if aged:
            if any(c['cls'] == 'P' for c in queue):
                n_promoted[0] += 1
            return aged[0]
        prem = [c for c in queue if c['cls'] == 'P']
        return prem[0] if prem else queue[0]

    def try_start(now):
        for j in range(N_SERVERS):
            if servers[j] is None and queue:
                c = pick(now)
                queue.remove(c)
                s = draw_service()
                servers[j] = {'arr': c['arr'], 'cls': c['cls'], 'cid': c['cid'], 'start': now,
                              'elapsed0': 0.0, 'total': s}
                waits[c['cls']].append(now - c['arr'])
                heapq.heappush(heap, (now + s, DEP, next(seq), j))
                log.append((now, 'start', c['cid'], j, c['cls']))

    while heap:
        now, kind, _, payload = heapq.heappop(heap)
        if now > period_len:
            break
        if kind == ARR:
            cls, c = payload
            queue.append({'arr': now, 'cls': cls, 'cid': c})
            log.append((now, 'arrive', c, None, cls))
        else:
            srv = servers[payload]
            log.append((now, 'depart', srv['cid'], payload, srv['cls']))
            servers[payload] = None
        try_start(now)

    end_state = {
        'queue': [{'arr': c['arr'] - period_len, 'cls': c['cls']} for c in queue],
        'servers': [None if s is None else {'arr': s['arr'] - period_len, 'cls': s['cls'],
                                            'elapsed': s['elapsed0'] + period_len - s['start'],
                                            'total': s['total']} for s in servers],
    }
    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2), 'end_state': end_state, 'log': log,
            'arrivals_premium': arr_p, 'arrivals_standard': arr_s, 'service_used': service_used,
            'n_fallback': n_fallback[0], 'n_promoted': n_promoted[0]}
