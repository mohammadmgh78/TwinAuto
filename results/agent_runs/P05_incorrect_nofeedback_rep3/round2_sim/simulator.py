"""Discrete-event simulator of one 30-minute period of the call center.

Model identified from the historical data (details in sim/README.md):

* 3 agents, one physical queue, Premium (P) and Standard (S) customers.
* Dispatch is event driven (events = arrivals and call completions):
    - an arriving customer goes straight to the lowest-numbered idle, available agent;
      otherwise it joins the queue;
    - at every event, idle available agents (lowest-numbered first) take a customer from
      the queue.
* Queue discipline: longest-waiting customer overall (FIFO across classes), except that
  "urgent" Standard customers jump the queue: a fraction `flag_p` of Standard customers
  become urgent once they have waited `cutoff` minutes (urgent customers are served
  first, in arrival order).  The cutoff changes from day to day; since the day is not
  known it is drawn per call from the fitted day-level values.
* Standard customers abandon: a fraction `patience.S.frac` are impatient with
  exponential patience (mean `patience.S.mean`); the others (and all Premium) never hang up.
* Agent breaks: an agent listed in `breaks` takes no new call during `periods_off`
  (it finishes the call in progress) and is back at the start of the next period,
  picking up work at the first event.
* Agent `pause_agent` occasionally pauses after a call (prob `pause_p`, exponential
  duration with mean `pause_mean`); the end of a pause is not an event.
* Service times are lognormal: log-mean `mu` (+`agent_shift[k]`, Agent 3 is slower)
  (+`wait_shift` if the customer waited at least `wait_threshold` minutes).
"""
import heapq
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
T_END = 30.0
FLAG_STAY = 1.5  # typical time (min) an urgent Standard customer still waits after the cutoff
DEBUG = None  # set to a list to record (agent, duration, fixed?, class, wait, time) of starts
LAST_INFO = None
PICKS = []  # debug: picks made while both classes wait


def _load(path=os.path.join(_HERE, 'params.json')):
    with open(path) as f:
        return json.load(f)


try:  # parameters loaded once at import
    _PARAMS = _load()
except (OSError, ValueError):  # params.json not created yet (e.g. while fitting)
    _PARAMS = None


def _svc_remaining(mu, sg, elapsed, rng):
    """Remaining service time of a lognormal(mu, sg) call that has already lasted `elapsed`."""
    if elapsed <= 0:
        return float(rng.lognormal(mu, sg))
    p0 = float(ndtr((math.log(elapsed) - mu) / sg))
    if p0 >= 1 - 1e-12:
        return 1e-3
    u = p0 + (1 - p0) * rng.random()
    u = min(max(u, 1e-15), 1 - 1e-15)
    x = math.exp(mu + sg * float(ndtri(u)))
    return max(x - elapsed, 1e-9)


def simulate_period(state, period, fixed, rng, params=None):
    """Simulate one 30-minute period and return {'y': (y1, y2)}."""
    global LAST_INFO
    if params is None:
        params = _PARAMS if _PARAMS is not None else _load()
    fixed = fixed or {}
    period = int(period)

    cut_vals = params['cutoff']['values']
    cutoff = float(cut_vals[rng.integers(len(cut_vals))])
    flag_p = float(params.get('flag_p', 0.0))
    pat = params.get('patience', {})
    pause_agent = params.get('pause_agent')
    pause_p = float(params.get('pause_p', 0.0))
    pause_mean = float(params.get('pause_mean', 1.0))
    svc_par = params['service']

    servers_in = state.get('servers') or [None, None, None]
    nag = len(servers_in)
    off = [False] * nag
    for b in params.get('breaks', []):
        if b['agent'] < nag and period in b['periods_off']:
            off[b['agent']] = True

    shifts = svc_par.get('agent_shift', [])

    def svc_params(k, wait):
        mu = float(svc_par['mu']) + (float(shifts[k]) if k < len(shifts) else 0.0)
        if wait >= float(svc_par.get('wait_threshold', math.inf)):
            mu += float(svc_par.get('wait_shift', 0.0))
        return mu, float(svc_par['sigma'])

    # ---------- arrivals ----------
    arrivals = []
    for cls, key in (('P', 'arrivals_premium'), ('S', 'arrivals_standard')):
        lst = fixed.get(key)
        if lst is None:
            lam = float(params['arrival_rate'][cls][period]) * T_END
            n = int(rng.poisson(lam))
            lst = np.sort(rng.uniform(0.0, T_END, n)).tolist()
        arrivals.extend((float(a), cls) for a in lst)
    arrivals.sort()

    svc_fixed = fixed.get('service')
    svc_fixed = [float(x) for x in svc_fixed] if svc_fixed is not None else []
    n_started = [0]

    def next_service(k, wait):
        i = n_started[0]
        n_started[0] += 1
        if i < len(svc_fixed):
            return svc_fixed[i]
        mu, sg = svc_params(k, wait)
        return float(rng.lognormal(mu, sg))

    # ---------- customers ----------
    def posterior(prior, survival):
        # P(type | still waiting) when the type survives with prob `survival`
        num = prior * survival
        den = num + (1.0 - prior)
        return num / den if den > 0 else 0.0

    def new_customer(arr, cls, t_now):
        """Customer arriving at `arr`; t_now - arr is how long it has already waited."""
        w = max(t_now - arr, 0.0)
        c = {'arr': arr, 'cls': cls, 'dl': math.inf, 'flag': False}
        if cls == 'S':
            q = flag_p
            if w > cutoff:  # urgent customers do not stay long once past the cutoff
                q = posterior(flag_p, math.exp(-(w - cutoff) / FLAG_STAY))
            c['flag'] = bool(rng.random() < q)
        pc = pat.get(cls)
        if pc and pc.get('frac', 0) > 0:
            f = pc['frac'] if w <= 0 else posterior(pc['frac'], math.exp(-w / pc['mean']))
            if rng.random() < f:
                # exponential (memoryless) patience counted from t_now
                c['dl'] = t_now + float(rng.exponential(pc['mean']))
        return c

    queue = [new_customer(float(c['arr']), c['cls'], 0.0) for c in state.get('queue', [])]

    busy = [False] * nag
    avail_from = [0.0] * nag
    ev = []
    seq = [0]

    def push(t, typ, data):
        seq[0] += 1
        heapq.heappush(ev, (t, seq[0], typ, data))

    for k, s in enumerate(servers_in):
        if s is None:
            continue
        if s.get('total') is not None:
            rem = max(float(s['total']) - float(s['elapsed']), 0.0)
        else:
            wait = -float(s['elapsed']) - float(s['arr'])
            mu, sg = svc_params(k, wait)
            rem = _svc_remaining(mu, sg, float(s['elapsed']), rng)
        busy[k] = True
        push(rem, 'done', k)
    for a, cls in arrivals:
        push(a, 'arr', cls)

    waits = {'P': [], 'S': []}

    def purge(t):
        if queue:
            queue[:] = [c for c in queue if c['dl'] > t]

    def choose(t):
        for c in queue:
            if c['flag'] and t - c['arr'] >= cutoff:
                return c
        return queue[0]

    def idle_agents(t):
        return [k for k in range(nag) if not busy[k] and not off[k] and avail_from[k] <= t]

    def start(k, c, t):
        waits[c['cls']].append(t - c['arr'])
        d = next_service(k, t - c['arr'])
        if DEBUG is not None:
            DEBUG.append((k, d, n_started[0] <= len(svc_fixed), c['cls'], t - c['arr'], t))
        busy[k] = True
        push(t + d, 'done', k)

    def dispatch(t):
        for k in idle_agents(t):
            purge(t)
            if not queue:
                return
            c = choose(t)
            if DEBUG is not None:
                hasP = [x for x in queue if x['cls'] == 'P']
                hasS = [x for x in queue if x['cls'] == 'S']
                if hasP and hasS:
                    PICKS.append((c['cls'], c is queue[0], t - c['arr'], cutoff))
            queue.remove(c)
            start(k, c, t)

    while ev:
        t, _, typ, data = heapq.heappop(ev)
        if t >= T_END:
            break
        if typ == 'arr':
            purge(t)
            c = new_customer(t, data, t)
            idle = idle_agents(t)
            if idle:
                start(idle[0], c, t)
            else:
                queue.append(c)
            dispatch(t)
        else:  # call completion
            k = data
            busy[k] = False
            if k == pause_agent and pause_p > 0 and rng.random() < pause_p:
                avail_from[k] = t + float(rng.exponential(pause_mean))
            dispatch(t)

    purge(T_END)
    LAST_INFO = {'queue_end': len(queue), 'n_start': n_started[0]}
    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
