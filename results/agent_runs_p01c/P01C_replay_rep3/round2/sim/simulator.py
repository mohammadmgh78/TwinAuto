"""Discrete-event simulator of the two-server help desk (System description in CLAUDE.md).

Logic implemented:
- Capacity 8 in system (queue + in service). An arrival that finds 8 in system
  (after all departures at the same instant) balks: 'balk' event, no 'arrive'.
- One FCFS queue; servers always take the front customer; non-preemptive.
- Server 1 rule: start front customer whenever idle and queue non-empty
  (applied after every event: arrival, departure of either server).
- Server 2 rule: start front customer only if idle and >= 3 customers waiting
  (a just-joined customer is counted, after Server 1's possible start);
  applied only (1) after a Server 2 departure and (2) after an admitted arrival
  joins the queue (after Server 1's rule has been applied).
- Same instant: departures first (Server 1 before Server 2), then arrivals one by
  one. A start with requirement 0 departs at the same instant (it is processed as a
  departure at that instant, before any remaining arrival at that instant).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
S2_THRESHOLD = 3
INF = math.inf

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None


# ----------------------------------------------------------------- input models
def _sample_service(rng, mu, sigma):
    return float(np.exp(mu + sigma * rng.standard_normal()))


def _sample_conditional_total(rng, mu, sigma, e):
    """Draw S ~ lognormal(mu, sigma) conditional on S > e (inverse CDF on the tail)."""
    if e <= 0:
        return _sample_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    sf = float(ndtr(-z_e))  # P(Z > z_e)
    if sf > 0.0:
        v = rng.uniform()
        # z = isf(v * sf): uniform over the tail; 1 - v in (0, 1] keeps u > 0
        u = (1.0 - v) * sf
        z = -float(ndtri(u))
        z = max(z, z_e)
    else:
        # extreme tail: normal tail is approximately z_e + Exp(z_e)
        z = z_e + rng.exponential(1.0 / max(z_e, 1e-12))
    s = float(math.exp(mu + sigma * z))
    return max(s, e)


# -------------------------------------------------------------------- simulator
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("no params given and sim/params.json not found")
    mu = float(params["service_lognormal"]["mu"])
    sigma = float(params["service_lognormal"]["sigma"])
    rate = float(params["arrival_rates"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    # ---- ids
    state = state or {}
    q_arr = list(state.get("queue") or [])
    servers_in = list(state.get("servers") or [None, None])
    while len(servers_in) < 2:
        servers_in.append(None)
    ids = state.get("ids")
    if ids is not None:
        q_ids = list(ids.get("queue") or [])
        s_ids = list(ids.get("servers") or [None, None])
    else:
        q_ids = []
        s_ids = [None, None]
    if len(q_ids) != len(q_arr):
        q_ids = [-(i + 1) for i in range(len(q_arr))]
    while len(s_ids) < 2:
        s_ids.append(None)
    for k, default in ((0, -100), (1, -101)):
        if servers_in[k] is not None and s_ids[k] is None:
            s_ids[k] = default

    # queue entries: [arrival_time, id]
    queue = [[float(a), cid] for a, cid in zip(q_arr, q_ids)]

    # server entries: dict(arr, id, start, total, dep)
    servers = [None, None]
    for k in range(2):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed") or 0.0)
        total = s.get("total")
        if total is None:
            total = _sample_conditional_total(rng, mu, sigma, e)
        total = float(total)
        rem = max(total - e, 0.0)
        servers[k] = {"arr": float(s["arr"]), "id": s_ids[k], "start": t_start - e,
                      "total": total, "dep": t_start + rem}

    # ---- arrivals
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arr) if float(a) >= t_start]
        arr_list.sort(key=lambda x: (x[0], x[1]))
        arr_idx = [0]

        def next_arrival():
            if arr_idx[0] < len(arr_list):
                return arr_list[arr_idx[0]]
            return (INF, None)

        def pop_arrival():
            arr_idx[0] += 1
    else:
        sim_state = {"t": None, "n": 0}

        def _gen(prev):
            if rate <= 0:
                return INF
            return prev + rng.exponential(1.0 / rate)

        sim_state["t"] = _gen(t_start) if t_start < t_stop else INF

        def next_arrival():
            t = sim_state["t"]
            if t >= t_stop:
                return (INF, None)
            return (t, sim_state["n"])

        def pop_arrival():
            sim_state["n"] += 1
            sim_state["t"] = _gen(sim_state["t"])

    # ---- services for customers starting at/after t_start
    fixed_srv = list(fixed.get("service") or [])
    srv_idx = [0]

    def next_service():
        if srv_idx[0] < len(fixed_srv):
            v = float(fixed_srv[srv_idx[0]])
            srv_idx[0] += 1
            return v
        return _sample_service(rng, mu, sigma)

    # ---- bookkeeping
    events = []
    dep_times_in_system = []
    n_balk = 0
    s2_busy = 0.0
    # Server 2 busy time accounting: busy from max(start, t_start) to min(dep, t_stop)
    s2_busy_since = [t_start if servers[1] is not None else None]

    def log(t, ev, cid, srv):
        if record:
            events.append((t, ev, cid, srv))

    def start(k, t):
        a, cid = queue.pop(0)
        total = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": total, "dep": t + total}
        log(t, "start", cid, k + 1)
        if k == 1:
            s2_busy_since[0] = t

    def rule_s1(t):
        if servers[0] is None and queue:
            start(0, t)

    def rule_s2(t):
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    def depart(k, t):
        nonlocal s2_busy
        c = servers[k]
        servers[k] = None
        log(t, "depart", c["id"], k + 1)
        dep_times_in_system.append(t - c["arr"])
        if k == 1:
            s2_busy += t - s2_busy_since[0]
            s2_busy_since[0] = None
            rule_s1(t)
            rule_s2(t)
        else:
            rule_s1(t)

    initial_s1_check_done = False
    while True:
        d1 = servers[0]["dep"] if servers[0] is not None else INF
        d2 = servers[1]["dep"] if servers[1] is not None else INF
        ta, aid = next_arrival()
        # departures at t_start are processed first; then Server 1's rule is
        # applied once to the given state (Server 1 never idles with a queue).
        if not initial_s1_check_done and not (min(d1, d2) <= t_start and min(d1, d2) < t_stop):
            initial_s1_check_done = True
            if t_start < t_stop:
                rule_s1(t_start)
            continue
        t = min(d1, d2, ta)
        if t >= t_stop:
            break
        if d1 <= t:
            depart(0, d1)
        elif d2 <= t:
            depart(1, d2)
        else:
            pop_arrival()
            n_in = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if n_in >= CAPACITY:
                n_balk += 1
                log(ta, "balk", aid, None)
            else:
                queue.append([ta, aid])
                log(ta, "arrive", aid, None)
                rule_s1(ta)
                rule_s2(ta)

    if s2_busy_since[0] is not None:
        s2_busy += t_stop - s2_busy_since[0]
    width = t_stop - t_start
    y2 = s2_busy / width if width > 0 else float("nan")
    y1 = float(np.mean(dep_times_in_system)) if dep_times_in_system else float("nan")

    out = {"y": (y1, y2), "n_balk": int(n_balk)}
    if record:
        out["events"] = events
        end_servers = []
        for k in range(2):
            c = servers[k]
            if c is None:
                end_servers.append(None)
            else:
                end_servers.append({"arr": c["arr"], "elapsed": t_stop - c["start"],
                                    "total": c["total"]})
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [cid for _, cid in queue],
                    "servers": [c["id"] if c is not None else None for c in servers]},
        }
    return out
