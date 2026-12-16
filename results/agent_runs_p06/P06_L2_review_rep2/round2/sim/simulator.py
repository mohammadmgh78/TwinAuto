"""Discrete-event simulator of the call centre (see the System description).

Logic: three agents, one queue with no limit, non-preemptive service.
Arrival: lowest-numbered idle agent starts service, otherwise join the queue.
Agent becomes free (departure): if queue empty stay idle; otherwise take
  1. W = longest-waiting Standard customer, w = its wait, n_S = number of
     waiting Standard customers (including W); if w + 0.5 * n_S >= 5 take W,
  2. else the longest-waiting Premium customer,
  3. else the longest-waiting Standard customer.
Same instant: all departures (agent 1, 2, 3) first, then arrivals (Premium first).
Service requirements: lognormal(m, s) on ln scale; remaining service of a
customer in service at t_start (total unknown) is drawn from the lognormal
conditioned on exceeding its elapsed service e.
"""

import json
import math
import os
from statistics import NormalDist

import numpy as np


_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
with open(_PARAMS_PATH, "r", encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

RULE1_WAIT_LIMIT = 5.0  # rule 1 threshold on w + 0.5 * n_S
RULE1_NS_WEIGHT = 0.5
_STD_NORMAL = NormalDist()
_P_EPS = 1e-12


class _Cust:
    __slots__ = ("id", "arr", "cls", "start", "total", "dep", "agent")

    def __init__(self, cid, arr, cls):
        self.id = cid
        self.arr = arr
        self.cls = cls
        self.start = None
        self.total = None
        self.dep = None
        self.agent = None


def _select_from_queue(queue, t):
    """Return the index in queue of the customer to serve at time t, or None."""
    if not queue:
        return None
    idx_s = None
    idx_p = None
    n_s = 0
    for i, c in enumerate(queue):  # queue is in arrival order
        if c.cls == "S":
            n_s += 1
            if idx_s is None:
                idx_s = i
        elif c.cls == "P" and idx_p is None:
            idx_p = i
    # Rule 1: W = longest-waiting Standard; w + 0.5 * n_S >= 5 -> take W
    if idx_s is not None:
        w = t - queue[idx_s].arr
        if w + RULE1_NS_WEIGHT * n_s >= RULE1_WAIT_LIMIT:
            return idx_s
    # Rule 2
    if idx_p is not None:
        return idx_p
    # Rule 3
    return idx_s


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    P = _DEFAULT_PARAMS if params is None else params
    lam_p = float(P["lam_p"][period])
    lam_s = float(P["lam_s"][period])
    m = float(P["m"])
    s = float(P["s"])

    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fx_p = fixed.get("arrivals_premium")
    fx_s = fixed.get("arrivals_standard")
    fx_svc = fixed.get("service")
    svc_list = list(fx_svc) if fx_svc is not None else None
    svc_ptr = [0]  # index of the next fixed service requirement to use

    ids_in = state.get("ids")

    # ---- initial state -------------------------------------------------
    queue = []
    q_ids = ids_in.get("queue") if ids_in else None
    for i, c in enumerate(state.get("queue") or []):
        cid = q_ids[i] if q_ids is not None else -1 - i
        cust = _Cust(cid, float(c["arr"]), c["cls"])
        queue.append(cust)

    busy = [None, None, None]
    s_ids = ids_in.get("servers") if ids_in else None
    servers = state.get("servers") or [None, None, None]
    for a in range(3):
        sv = servers[a]
        if sv is None:
            continue
        if s_ids is not None:
            sid = s_ids[a]
        else:
            sid = -100 - a
        cust = _Cust(sid, float(sv["arr"]), sv["cls"])
        elapsed = float(sv["elapsed"])
        total = sv.get("total")
        if total is None:
            total = _draw_conditional_total(rng, elapsed, m, s)
        total = float(total)
        cust.total = total
        cust.start = t_start - elapsed
        cust.agent = a + 1
        cust.dep = t_start + (total - elapsed)
        busy[a] = cust

    # ---- arrivals ------------------------------------------------------
    # Each item: (time, class_rank, cls, id)
    both_fixed = fx_p is not None and fx_s is not None
    if fx_p is None:
        times_p = _poisson_times(rng, lam_p, t_start, t_stop)
    else:
        times_p = [float(t) for t in fx_p]
    if fx_s is None:
        times_s = _poisson_times(rng, lam_s, t_start, t_stop)
    else:
        times_s = [float(t) for t in fx_s]

    items = [(t, 0, "P") for t in times_p] + [(t, 1, "S") for t in times_s]
    items.sort(key=lambda x: (x[0], x[1]))  # stable: same time & class keeps order

    arrivals = []
    if both_fixed:
        # ids are positions among all arrivals of the period
        for pos, (t, _, cls) in enumerate(items):
            if t_start <= t < t_stop:
                arrivals.append((t, cls, pos))
    else:
        # ids numbered 0, 1, 2, ... from t_start on, in order of time
        k = 0
        for t, _, cls in items:
            if t_start <= t < t_stop:
                arrivals.append((t, cls, k))
                k += 1

    # ---- simulation loop -------------------------------------------------
    events = [] if record else None
    started = []  # customers that start service within the window
    arr_i = 0
    n_arr = len(arrivals)
    INF = math.inf

    while True:
        # Next departure (lowest agent number among ties)
        td = INF
        da = None
        for a in range(3):
            c = busy[a]
            if c is not None and c.dep < td:
                td = c.dep
                da = a
        ta = arrivals[arr_i][0] if arr_i < n_arr else INF

        if da is not None and td < t_stop and td <= ta:
            # Departure at td by agent da
            c = busy[da]
            busy[da] = None
            if events is not None:
                events.append((td, "depart", c.id, da + 1, c.cls))
            qi = _select_from_queue(queue, td)
            if qi is not None:
                nxt = queue.pop(qi)
                _start(nxt, da, td, busy, rng, m, s, svc_list, svc_ptr,
                       started, events)
        elif arr_i < n_arr and ta < t_stop:
            t, cls, cid = arrivals[arr_i]
            arr_i += 1
            c = _Cust(cid, t, cls)
            if events is not None:
                events.append((t, "arrive", cid, None, cls))
            idle = [a for a in range(3) if busy[a] is None]
            if idle:
                a = idle[0]
                _start(c, a, t, busy, rng, m, s, svc_list, svc_ptr,
                       started, events)
            else:
                queue.append(c)
        else:
            break

    # ---- outputs -----------------------------------------------------------
    y1 = _mean_wait(started, "P")
    y2 = _mean_wait(started, "S")
    result = {"y": (y1, y2)}

    if record:
        end_queue = [{"arr": c.arr, "cls": c.cls} for c in queue]
        end_servers = []
        end_s_ids = []
        for a in range(3):
            c = busy[a]
            if c is None:
                end_servers.append(None)
                end_s_ids.append(None)
            else:
                end_servers.append({
                    "arr": c.arr,
                    "cls": c.cls,
                    "elapsed": t_stop - c.start,
                    "total": c.total,
                })
                end_s_ids.append(c.id)
        result["events"] = events
        result["state"] = {
            "queue": end_queue,
            "servers": end_servers,
            "ids": {"queue": [c.id for c in queue], "servers": end_s_ids},
        }
    return result


def _draw_conditional_total(rng, e, m, s):
    """Total service requirement of a customer in service with elapsed e,
    drawn from the lognormal(m, s) conditioned on exceeding e:
    total = F^-1(F(e) + U (1 - F(e))), U ~ Uniform(0, 1)."""
    if e > 0.0:
        F = _STD_NORMAL.cdf((math.log(e) - m) / s)
    else:
        F = 0.0
    U = rng.uniform(0.0, 1.0)
    p = F + U * (1.0 - F)
    p = min(max(p, _P_EPS), 1.0 - _P_EPS)  # guard against floating-point edges
    total = math.exp(m + s * _STD_NORMAL.inv_cdf(p))
    return max(total, e)  # the total cannot be below the elapsed service


def _poisson_times(rng, rate, t_start, t_stop):
    """Homogeneous Poisson arrival times in [t_start, t_stop) with given rate."""
    out = []
    if rate <= 0.0 or t_stop <= t_start:
        return out
    t = t_start
    scale = 1.0 / rate
    while True:
        t += rng.exponential(scale)
        if t >= t_stop:
            break
        out.append(t)
    return out


def _start(c, a, t, busy, rng, m, s, svc_list, svc_ptr, started, events):
    """Start service of customer c at agent index a at time t.

    The service requirement is taken from the fixed list if one is given and
    not exhausted (svc_ptr is a one-element list used as a counter); otherwise
    it is drawn fresh from the lognormal(m, s) model."""
    ptr = svc_ptr[0]
    if svc_list is not None and ptr < len(svc_list):
        total = float(svc_list[ptr])
        svc_ptr[0] = ptr + 1
    else:
        total = float(rng.lognormal(m, s))
    c.start = t
    c.total = total
    c.dep = t + total
    c.agent = a + 1
    busy[a] = c
    started.append(c)
    if events is not None:
        events.append((t, "start", c.id, a + 1, c.cls))


def _mean_wait(started, cls):
    waits = [c.start - c.arr for c in started if c.cls == cls]
    if not waits:
        return float("nan")
    return float(sum(waits) / len(waits))
