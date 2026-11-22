"""Discrete-event simulator of the call center, one 30-minute period at a time.

Model (estimated from data/history.jsonl by sim/fit.py):
- Arrivals: Poisson per class, constant rate within each half-hour period.
- Agents: 3. Agent 2 is on a break during periods 5 and 6: it finishes the call
  in progress at the start of period 5 but starts no new call before period 7.
- Service: lognormal; log-mean depends on the agent (Agent 3 is slower) and on
  whether the customer waited at least `svc_wait_thr` minutes; common log-sd.
  Durations in `fixed['service']` are used in start order instead.
- Abandonment: a waiting customer hangs up when its patience runs out. Patience
  is a mixture of exponentials per class (a component with mean None never
  abandons). Customers already waiting at the period start get a patience
  drawn conditionally on the time they have already waited.
- Dispatch: when an agent is free (lowest-numbered first) it takes a customer
  according to params['rule'] (see `_choose`).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0
INF = math.inf
_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None


def _load_default():
    global _DEFAULT_PARAMS
    if _DEFAULT_PARAMS is None:
        with open(os.path.join(_HERE, 'params.json')) as f:
            _DEFAULT_PARAMS = json.load(f)
    return _DEFAULT_PARAMS


try:
    _load_default()
except Exception:  # params.json may not exist yet
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- service
def _ln_mu(params, agent, wait):
    mu = params['svc_mu'][agent]
    if wait >= params['svc_wait_thr'] - 1e-12:
        mu += params['svc_wait_eff']
    return mu


def _draw_service(params, agent, wait, rng):
    return float(math.exp(_ln_mu(params, agent, wait) + params['svc_sigma'] * rng.standard_normal()))


def _draw_remaining(params, agent, wait, elapsed, rng):
    """Remaining service time of a lognormal call that has already lasted `elapsed`."""
    mu = _ln_mu(params, agent, wait)
    sd = params['svc_sigma']
    if elapsed <= 0:
        return _draw_service(params, agent, wait, rng)
    z0 = (math.log(elapsed) - mu) / sd
    p0 = float(ndtr(z0))
    if 1.0 - p0 < 1e-12:
        return float(rng.exponential(sd * sd * elapsed / max(z0 * sd, 1e-3)))
    u = p0 + (1.0 - p0) * rng.random()
    u = min(max(u, 1e-16), 1 - 1e-16)
    total = math.exp(mu + sd * float(ndtri(u)))
    return max(total - elapsed, 1e-9)


# ---------------------------------------------------------------- patience
def _draw_patience(params, cls, waited, rng):
    """Residual patience of a customer of class cls that has already waited `waited` minutes."""
    mix = params['patience'][cls]
    ws = []
    for wgt, mean in mix:
        if mean is None:
            ws.append(wgt)
        else:
            ws.append(wgt * math.exp(-waited / mean))
    tot = sum(ws)
    if tot <= 0:
        return INF
    u = rng.random() * tot
    acc = 0.0
    for (wgt, mean), wv in zip(mix, ws):
        acc += wv
        if u < acc:
            return INF if mean is None else float(rng.exponential(mean))
    return INF


# ---------------------------------------------------------------- dispatch
def _choose(queue, t, agent, params, slots):
    """Index of the customer the free `agent` takes from `queue` (sorted by arrival)."""
    rule = params.get('rule', 'desc')
    cut = params.get('cutoff', 3.0)
    if rule == 'fifo':
        return 0
    iS = [i for i, c in enumerate(queue) if c['cls'] == 'S']
    iP = [i for i, c in enumerate(queue) if c['cls'] == 'P']
    if rule == 'desc':
        if iS and t - queue[iS[0]]['arr'] >= cut:
            return iS[0]
        return iP[0] if iP else iS[0]
    if rule == 'newest':
        # agents in params['newest_agents'] first check the most recently arrived Standard
        # customer; everybody otherwise serves the longest-waiting customer (FIFO) or uses
        # params['fallback'] ('fifo' or 'pfirst').
        na = params.get('_newest_now', params.get('newest_agents', [0, 1]))
        if agent in na and iS and t - queue[iS[-1]]['arr'] >= cut:
            return iS[-1]
        if params.get('fallback', 'fifo') == 'pfirst' and agent in na:
            return iP[0] if iP else iS[0]
        return 0
    if rule == 'slot':
        c = slots[agent]
        if c is not None and (params.get('slot_mode', 'cross') == 'cross' or t - c['arr'] >= cut):
            for i, x in enumerate(queue):
                if x is c:
                    return i
        reserved = [x for x in slots if x is not None]
        for i, x in enumerate(queue):
            if not any(x is y for y in reserved):
                return i
        return 0
    raise ValueError(rule)


def simulate_period(state, period, fixed, rng, params=None, return_details=False):
    if params is None:
        params = _load_default()
    T = PERIOD_LEN
    fixed = fixed or {}
    rule = params.get('rule', 'desc')
    cut = params.get('cutoff', 3.0)

    # ---------- arrivals ----------
    arrivals = []
    for cls, key in (('P', 'arrivals_premium'), ('S', 'arrivals_standard')):
        given = fixed.get(key)
        if given is not None:
            arrivals += [(float(a), cls) for a in given]
        else:
            lam = params['arr_rate'][cls][period]
            n = rng.poisson(lam * T)
            arrivals += [(float(a), cls) for a in rng.uniform(0.0, T, n)]
    arrivals.sort()
    svc_fixed = fixed.get('service')
    svc_fixed = list(svc_fixed) if svc_fixed is not None else None
    k_svc = 0

    # ---------- queue ----------
    queue = []
    for c in state.get('queue', []):
        a = float(c['arr'])
        queue.append({'arr': a, 'cls': c['cls'], 'dl': _draw_patience(params, c['cls'], -a, rng),
                      'esc': (c['cls'] == 'S' and -a >= cut)})
    queue.sort(key=lambda c: c['arr'])

    # ---------- servers ----------
    free_at = [0.0, 0.0, 0.0]
    in_srv = [None, None, None]
    for j, s in enumerate(state.get('servers', [None, None, None])):
        if s is None:
            free_at[j] = -1.0
            continue
        el = float(s.get('elapsed', 0.0))
        wait = -float(s['arr']) - el
        if s.get('total') is not None:
            tot = float(s['total'])
            rem = tot - el
        else:
            rem = _draw_remaining(params, j, wait, el, rng)
            tot = el + rem
        free_at[j] = max(rem, 0.0)
        in_srv[j] = {'arr': float(s['arr']), 'cls': s['cls'], 'start': -el, 'total': tot}

    off = params.get('breaks', {})
    avail = [period not in off.get(str(j), []) for j in range(3)]
    # an agent coming back from its break returns a little after the period start
    for j in range(3):
        if period in params.get('return_period', {}).get(str(j), []) and state['servers'][j] is None:
            free_at[j] = max(free_at[j], float(rng.exponential(params['return_delay_mean'])))

    # reservation slots (rule 'slot'): reconstructed approximately at period start
    slots = [None, None, None]
    slot_agents = params.get('slot_agents_by_period', {}).get(str(period), params.get('slot_agents', [0, 1, 2]))
    if rule == 'slot':
        for c in queue:
            if c['esc']:
                for j in slot_agents:
                    if slots[j] is None and avail[j]:
                        if rng.random() < params.get('slot_init_p', 0.0):
                            slots[j] = c
                        break

    nap = params.get('newest_agents_by_period', {}).get(str(period))
    if nap is not None:
        params = dict(params)
        params['_newest_now'] = nap
    waits = {'P': [], 'S': []}
    n_ab = 0
    now = 0.0
    ia = 0
    while True:
        na = arrivals[ia][0] if ia < len(arrivals) else INF
        if queue:
            cand = [max(free_at[j], now) for j in range(3) if avail[j]]
            tf = min(cand) if cand else INF
            tdl = min(c['dl'] for c in queue)
            if rule == 'slot' and params.get('slot_mode', 'cross') == 'cross':
                tes = [c['arr'] + cut for c in queue if c['cls'] == 'S' and not c['esc']]
                te = min(tes) if tes else INF
            else:
                te = INF
        else:
            tf = tdl = te = INF
        tn = min(na, tf, tdl, te)
        if tn >= T:
            break
        if tdl == tn:
            # abandonment
            c = min(queue, key=lambda x: x['dl'])
            queue.remove(c)
            for j in range(3):
                if slots[j] is c:
                    slots[j] = None
            n_ab += 1
            now = tdl
            continue
        if te == tn and te < tf and te < na:
            c = min((x for x in queue if x['cls'] == 'S' and not x['esc']), key=lambda x: x['arr'])
            c['esc'] = True
            empty = [j for j in slot_agents if slots[j] is None and avail[j]]
            if empty:
                if params.get('slot_assign', 'lowest') == 'random':
                    slots[empty[rng.integers(len(empty))]] = c
                else:
                    slots[empty[0]] = c
            now = te
            continue
        if tf == tn and tf <= na:
            t = tf
            j = min(jj for jj in range(3) if avail[jj] and max(free_at[jj], now) <= t + 1e-12)
            i = _choose(queue, t, j, params, slots)
            c = queue.pop(i)
            for jj in range(3):
                if slots[jj] is c:
                    slots[jj] = None
            w = t - c['arr']
            waits[c['cls']].append(w)
            if svc_fixed is not None and k_svc < len(svc_fixed):
                d = float(svc_fixed[k_svc])
            else:
                d = _draw_service(params, j, w, rng)
            k_svc += 1
            free_at[j] = t + d
            in_srv[j] = {'arr': c['arr'], 'cls': c['cls'], 'start': t, 'total': d}
            now = t
            continue
        # arrival
        a, cls = arrivals[ia]
        ia += 1
        cnew = {'arr': a, 'cls': cls, 'dl': a + _draw_patience(params, cls, 0.0, rng), 'esc': False}
        queue.append(cnew)
        if rule == 'slot' and params.get('slot_mode', 'cross') == 'arrival' and cls == 'S':
            cnew['esc'] = True
            empty = [j for j in slot_agents if slots[j] is None and avail[j]]
            if empty:
                if params.get('slot_assign', 'lowest') == 'random':
                    slots[empty[rng.integers(len(empty))]] = cnew
                else:
                    slots[empty[0]] = cnew
        now = a

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    out = {'y': (y1, y2)}
    if return_details:
        out['n_ab'] = n_ab
        out['n_start'] = k_svc
        servers = []
        for j in range(3):
            s = in_srv[j]
            if s is None or free_at[j] <= T:
                servers.append(None)
            else:
                servers.append({'arr': s['arr'] - T, 'cls': s['cls'], 'elapsed': T - s['start'], 'total': s['total']})
        out['end_state'] = {'queue': [{'arr': c['arr'] - T, 'cls': c['cls']} for c in queue], 'servers': servers}
    return out
