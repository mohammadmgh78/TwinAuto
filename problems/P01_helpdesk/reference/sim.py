"""P01 reference simulator: two-server help desk (trusted ground truth).

Implements the interface that every candidate simulator must follow:

    simulate_period(state, period, fixed, model, rng) -> dict

Arguments
---------
state  : system state at the start of the period (times relative to period start)
         {'queue':   [arrival_time, ...]            # waiting customers, FIFO order, times <= 0
          'servers': [None | {'arr': a,             # arrival time of the customer in service
                              'elapsed': e,         # service time already received
                              'total': s or None}]} # full service requirement. Used when given;
                                                    # the engine removes it when service is simulated
period : period of the day, 0..15 (selects the arrival rate)
fixed  : {'arrivals': list | None, 'service': list | None}
         arrivals: historical arrival times within the period (None = simulate)
         service:  historical service requirements in order of service start (None = simulate)
model  : fitted input models {'rates': [16 rates per min], 'mu': float, 'sigma': float}
rng    : numpy Generator

Returns {'y': (Y1, Y2), 'end_state': state, 'log': [...], 'arrivals_used': [...],
         'service_used': [...], 'n_balk': int, 'n_fallback': int}
  Y1 = mean time in system of customers departing in the period (nan if none)
  Y2 = fraction of the period that Server 2 is busy

Logic (ground truth, see problem.md):
  * 2 servers, FIFO, capacity K = 8 in system; arrivals finding K balk.
  * Server 1 takes the next waiting customer whenever it is free.
  * R1: Server 2 starts a new job only if at least 3 customers are waiting at that moment.
    Checked when Server 2 becomes free and whenever a customer joins the queue.
"""
import heapq
import itertools
import math

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0
CAPACITY = 8
OVERFLOW_THRESHOLD = 3
N_SERVERS = 2

# Ground-truth input models (hidden from agents). Lognormal with mean 1.6 min, CV 0.6.
# Two daily peaks; tuned in E0 so Server 2 works in ~74% of periods and ~14% of periods see balking.
TRUE_RATES = np.array([0.30, 0.40, 0.60, 0.90, 1.15, 0.90, 0.50, 0.35,
                       0.40, 0.60, 0.95, 1.20, 0.95, 0.60, 0.40, 0.30])
_SERVICE_MEAN, _SERVICE_CV = 1.6, 0.6
_SIGMA = math.sqrt(math.log(1 + _SERVICE_CV ** 2))
_MU = math.log(_SERVICE_MEAN) - _SIGMA ** 2 / 2
TRUE_MODEL = {'rates': TRUE_RATES, 'mu': _MU, 'sigma': _SIGMA}


def empty_state():
    return {'queue': [], 'servers': [None] * N_SERVERS}


def _residual_lognormal(elapsed, mu, sigma, rng):
    """Remaining service time of a job that has already received `elapsed`, drawn from the
    lognormal conditional on exceeding `elapsed` (inverse-cdf sampling)."""
    if elapsed <= 0:
        return rng.lognormal(mu, sigma)
    lo = ndtr((math.log(elapsed) - mu) / sigma)
    u = lo + (1.0 - lo) * rng.random()
    u = min(u, 1.0 - 1e-15)
    return max(math.exp(mu + sigma * ndtri(u)) - elapsed, 0.0)


def simulate_period(state, period, fixed, model, rng, period_len=PERIOD_LEN):
    mu, sigma = model['mu'], model['sigma']
    fixed_arr, fixed_svc = fixed.get('arrivals'), fixed.get('service')

    # --- service draws: replay the trace when fixed, fall back to the model when it runs out
    svc_idx = [0]
    n_fallback = [0]
    service_used = []

    def draw_service():
        if fixed_svc is not None:
            if svc_idx[0] < len(fixed_svc):
                v = fixed_svc[svc_idx[0]]
                svc_idx[0] += 1
            else:
                v = rng.lognormal(mu, sigma)
                n_fallback[0] += 1
        else:
            v = rng.lognormal(mu, sigma)
        service_used.append(v)
        return v

    # --- arrivals
    if fixed_arr is not None:
        arrivals = list(fixed_arr)
    else:
        rate = model['rates'][period]
        arrivals, t = [], 0.0
        while True:
            t += rng.exponential(1.0 / rate)
            if t >= period_len:
                break
            arrivals.append(t)

    heap, seq = [], itertools.count()
    DEP, ARR = 0, 1  # departures before arrivals at equal times
    log = []

    queue = [(a, -(i + 1)) for i, a in enumerate(state['queue'])]  # (arrival time, customer id)
    servers = [None] * N_SERVERS  # dict(arr, cid, start, elapsed0, total)
    for j, srv in enumerate(state['servers']):
        if srv is None:
            continue
        if srv.get('total') is not None:  # known requirement (true system, or service fixed)
            remaining = srv['total'] - srv['elapsed']
        else:
            remaining = _residual_lognormal(srv['elapsed'], mu, sigma, rng)
        cid = -(100 + j)
        servers[j] = {'arr': srv['arr'], 'cid': cid, 'start': 0.0,
                      'elapsed0': srv['elapsed'], 'total': srv['elapsed'] + remaining}
        heapq.heappush(heap, (remaining, DEP, next(seq), j))
    for i, a in enumerate(arrivals):
        heapq.heappush(heap, (a, ARR, next(seq), i))

    s2_busy_since = 0.0 if servers[1] is not None else None
    s2_busy = 0.0
    sojourns = []
    n_balk = 0

    def start(j, now):
        nonlocal s2_busy_since
        arr, cid = queue.pop(0)
        s = draw_service()
        servers[j] = {'arr': arr, 'cid': cid, 'start': now, 'elapsed0': 0.0, 'total': s}
        heapq.heappush(heap, (now + s, DEP, next(seq), j))
        log.append((now, 'start', cid, j))
        if j == 1:
            s2_busy_since = now

    def try_s1(now):
        if servers[0] is None and queue:
            start(0, now)

    def try_s2(now):  # rule R1
        if servers[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
            start(1, now)

    while heap:
        now, kind, _, payload = heapq.heappop(heap)
        if now > period_len:
            break
        if kind == ARR:
            cid = payload
            n_sys = len(queue) + sum(s is not None for s in servers)
            if n_sys >= CAPACITY:
                n_balk += 1
                log.append((now, 'balk', cid, None))
                continue
            log.append((now, 'arrive', cid, None))
            queue.append((now, cid))
            try_s1(now)
            try_s2(now)
        else:
            j = payload
            srv = servers[j]
            sojourns.append(now - srv['arr'])
            log.append((now, 'depart', srv['cid'], j))
            servers[j] = None
            if j == 0:
                try_s1(now)
            else:
                s2_busy += now - s2_busy_since
                s2_busy_since = None
                try_s2(now)

    if s2_busy_since is not None:
        s2_busy += period_len - s2_busy_since

    end_state = {
        'queue': [a - period_len for a, _ in queue],
        'servers': [None if s is None else
                    {'arr': s['arr'] - period_len,
                     'elapsed': s['elapsed0'] + period_len - s['start'],
                     'total': s['total']}
                    for s in servers],
    }
    y1 = float(np.mean(sojourns)) if sojourns else float('nan')
    y2 = s2_busy / period_len
    return {'y': (y1, y2), 'end_state': end_state, 'log': log,
            'arrivals_used': arrivals, 'service_used': service_used,
            'n_balk': n_balk, 'n_fallback': n_fallback[0]}
