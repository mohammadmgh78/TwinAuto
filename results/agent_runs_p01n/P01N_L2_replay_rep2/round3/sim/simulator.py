"""Discrete-event simulator of the two-server help desk.

Implements the System description in CLAUDE.md. Parameters come from fit()
(stored in sim/params.json, loaded once at import).
"""
import heapq
import json
import math
import os
from collections import deque
from statistics import NormalDist

PERIOD_LEN = 30.0      # minutes; arrivals are generated up to this time
CAPACITY = 8           # max customers in the system (queue + service)
S2_THRESHOLD = 3       # Rule S2: at least this many waiting

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, 'params.json')

try:
    with open(_PARAMS_PATH, encoding='utf-8') as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:
    _DEFAULT_PARAMS = None


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        if _DEFAULT_PARAMS is None:
            raise RuntimeError('no params given and sim/params.json not found; run fit.py')
        params = _DEFAULT_PARAMS
    lam = float(params['lambda'][int(period)])
    M = float(params['M'])
    S = float(params['S'])
    std_normal = NormalDist(0.0, 1.0)

    t_start = float(t_start)
    t_stop = float(t_stop)

    # ------------------------------------------------------------------ inputs
    # Fixed or simulated arrivals: list of (time, id), sorted by time.
    if fixed.get('arrivals') is not None:
        all_arr = [(float(t), i) for i, t in enumerate(fixed['arrivals'])]
    else:
        all_arr = []
        if lam > 0.0:
            t = t_start
            k = 0
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= PERIOD_LEN:
                    break
                all_arr.append((t, k))
                k += 1
    all_arr.sort(key=lambda x: (x[0], x[1]))
    arrivals = [(t, i) for (t, i) in all_arr if t_start <= t < t_stop]
    arr_idx = 0

    svc_list = fixed.get('service')
    svc_pos = 0

    def draw_service():
        """Service requirement for a customer that starts service."""
        nonlocal svc_pos
        if svc_list is not None and svc_pos < len(svc_list):
            v = float(svc_list[svc_pos])
            svc_pos += 1
            return v
        return float(rng.lognormal(M, S))

    # ------------------------------------------------------------------ state
    q_arr = list(state.get('queue', []))
    s_in = list(state.get('servers', [None, None]))
    ids_in = state.get('ids')
    if ids_in is None:
        q_ids = [-(i + 1) for i in range(len(q_arr))]
        s_ids = [
            -100 if s_in[0] is not None else None,
            -101 if s_in[1] is not None else None,
        ]
    else:
        q_ids = list(ids_in['queue'])
        s_ids = list(ids_in['servers'])

    queue = deque((float(a), q_ids[i]) for i, a in enumerate(q_arr))

    # servers[k] (k = 0 for Server 1, 1 for Server 2) is None or a dict:
    #   arr, id, anchor (time from which elapsed counts), base (elapsed at anchor),
    #   comp (completion time), total (known total, or None)
    servers = [None, None]
    heap = []   # (completion time, server index); departures
    events = []
    y1_sum = 0.0
    y1_n = 0
    busy2 = 0.0
    n_balk = 0

    for k in range(2):
        s = s_in[k]
        if s is None:
            continue
        elapsed = float(s['elapsed'])
        total = s.get('total')
        if total is not None:
            total = float(total)
            comp = t_start + max(0.0, total - elapsed)
        else:
            # Total drawn at t_start from the lognormal conditioned on exceeding
            # the elapsed time: u ~ U(F(e), 1), total = F^-1(u); remaining = total - e.
            F_e = std_normal.cdf((math.log(elapsed) - M) / S) if elapsed > 0.0 else 0.0
            u = rng.uniform(F_e, 1.0)
            u = min(max(u, 1e-300), 1.0 - 1e-16)   # guard the open interval for inv_cdf
            total = math.exp(M + S * std_normal.inv_cdf(u))
            comp = t_start + max(0.0, total - elapsed)
        servers[k] = {
            'arr': float(s['arr']), 'id': s_ids[k],
            'anchor': t_start, 'base': elapsed,
            'comp': comp, 'total': total,
        }
        heapq.heappush(heap, (comp, k))

    # ------------------------------------------------------------------ rules
    def start_service(k, t):
        arr, cid = queue.popleft()
        s = draw_service()
        servers[k] = {
            'arr': arr, 'id': cid,
            'anchor': t, 'base': 0.0,
            'comp': t + s, 'total': s,
        }
        heapq.heappush(heap, (t + s, k))
        if record:
            events.append((t, 'start', cid, k + 1))

    def check_s1(t):
        if servers[0] is None and queue:
            start_service(0, t)

    def check_s2(t):
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(1, t)

    # Start rules applied to the given state at t_start (only if events happen).
    if t_stop > t_start:
        check_s1(t_start)
        check_s2(t_start)

    # ------------------------------------------------------------------ loop
    while True:
        t_dep = heap[0][0] if heap else math.inf
        t_arr = arrivals[arr_idx][0] if arr_idx < len(arrivals) else math.inf

        if t_dep <= t_arr and t_dep < t_stop:
            t, k = heapq.heappop(heap)
            cust = servers[k]
            y1_sum += t - cust['arr']
            y1_n += 1
            if k == 1:
                busy2 += t - cust['anchor']
            if record:
                events.append((t, 'depart', cust['id'], k + 1))
            servers[k] = None
            if k == 0:
                check_s1(t)
            else:
                check_s2(t)

        elif t_arr < t_stop:
            t, cid = arrivals[arr_idx]
            arr_idx += 1
            n_in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if n_in_system >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, 'balk', cid, None))
            else:
                queue.append((t, cid))
                if record:
                    events.append((t, 'arrive', cid, None))
                check_s1(t)
                check_s2(t)

        else:
            break

    # ------------------------------------------------------------------ outputs
    if servers[1] is not None and t_stop > t_start:
        busy2 += t_stop - servers[1]['anchor']

    y1 = (y1_sum / y1_n) if y1_n > 0 else float('nan')
    window = t_stop - t_start
    y2 = (busy2 / window) if window > 0 else 0.0

    result = {'y': (y1, y2), 'n_balk': int(n_balk)}

    if record:
        out_servers = []
        out_ids = []
        for k in range(2):
            c = servers[k]
            if c is None:
                out_servers.append(None)
                out_ids.append(None)
                continue
            elapsed = c['base'] + (t_stop - c['anchor'])
            if c['total'] is not None:
                total = c['total']
            else:
                total = c['base'] + c['comp'] - c['anchor']
            out_servers.append({'arr': c['arr'], 'elapsed': elapsed, 'total': total})
            out_ids.append(c['id'])
        result['events'] = events
        result['state'] = {
            'queue': [a for a, _ in queue],
            'servers': out_servers,
            'ids': {'queue': [cid for _, cid in queue], 'servers': out_ids},
        }

    return result
