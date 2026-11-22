"""Discrete-event simulator of the two-server help desk (one FCFS queue).

Logic (System description, implemented literally):
  * Capacity 8 in system (waiting + in service). An arrival that finds 8 balks.
  * One FCFS queue; any server that starts takes the head of the queue; non-preemptive.
  * Server 1 starts the head whenever idle and the queue is non-empty; checked when a
    customer joins the queue and when Server 1 finishes.
  * Server 2 starts the head only if idle and >= 5 customers are waiting (including the
    one it would take, after Server 1 has taken its customer); checked only when
    Server 2 finishes or when a customer joins the queue.
  * Same-instant order: departures, then arrivals (balk check, join), then starts
    (Server 1 first, then Server 2).
  * At t_start, the start phase of that instant is also evaluated for the given state
    (the state is "just before any event at t_start", so starts pending at t_start --
    e.g. a customer who joined at t_start but has not yet been started -- are processed).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
S2_THRESHOLD = 5

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

_INF = float("inf")


def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_service_given_elapsed(rng, mu, sigma, e):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > e."""
    if e <= 0.0:
        return _draw_service(rng, mu, sigma)
    a = (math.log(e) - mu) / sigma
    sf_a = float(ndtr(-a))  # P(Z > a)
    u = rng.uniform()
    if sf_a <= 0.0:
        # e is far in the tail: use the exponential-tail approximation of the normal.
        z = a + (-math.log(1.0 - u)) / max(a, 1e-12)
    else:
        q = (1.0 - u) * sf_a  # in (0, sf_a]
        if q <= 0.0:
            q = sf_a * 1e-16
        z = -float(ndtri(q))  # inverse survival
        if z < a:
            z = a
    s = math.exp(mu + sigma * z)
    if s <= e:
        s = math.nextafter(e, _INF)
    return s


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
        if params is None:
            raise RuntimeError("no params given and sim/params.json not found")
    mu = float(params["service_lognormal"]["mu"])
    sigma = float(params["service_lognormal"]["sigma"])
    rate = float(params["arrival_rate"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    # ---------------- initial state ----------------
    ids = state.get("ids") or {}
    q_times = [float(a) for a in (state.get("queue") or [])]
    q_ids = list(ids.get("queue") or [-(i + 1) for i in range(len(q_times))])
    queue = [[a, c] for a, c in zip(q_times, q_ids)]  # [arrival, id]

    srv_ids = list(ids.get("servers") or [-100, -101])
    servers = [None, None]  # each: dict(arr, id, start, total, dep)
    in_srv = list(state.get("servers") or [None, None])
    for k in range(2):
        s = in_srv[k] if k < len(in_srv) else None
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_service_given_elapsed(rng, mu, sigma, e)
        tot = float(tot)
        cid = srv_ids[k] if k < len(srv_ids) and srv_ids[k] is not None else (-100 - k)
        start = t_start - e
        servers[k] = {"arr": float(s["arr"]), "id": cid, "start": start,
                      "total": tot, "dep": t_start + max(tot - e, 0.0)}

    # ---------------- inputs ----------------
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arr) if float(a) >= t_start]
        arr_pos = 0

        def next_arrival():
            return arr_list[arr_pos][0] if arr_pos < len(arr_list) else _INF
    else:
        sim_next = [t_start + rng.exponential(1.0 / rate) if rate > 0 else _INF]
        sim_id = [0]

        def next_arrival():
            return sim_next[0]

    fixed_svc = fixed.get("service")
    svc_list = [float(x) for x in fixed_svc] if fixed_svc is not None else []
    svc_pos = [0]

    def new_service():
        if svc_pos[0] < len(svc_list):
            v = svc_list[svc_pos[0]]
            svc_pos[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    # ---------------- outputs ----------------
    events = []
    sojourn_sum = 0.0
    n_dep = 0
    n_balk = 0
    s2_busy = 0.0

    def start_service(k, t):
        a, cid = queue.pop(0)
        tot = new_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": tot, "dep": t + tot}
        if record:
            events.append((t, "start", cid, k + 1))

    t_prev = t_start
    first = True
    while True:
        d1 = servers[0]["dep"] if servers[0] is not None else _INF
        d2 = servers[1]["dep"] if servers[1] is not None else _INF
        ta = next_arrival()
        t = min(d1, d2, ta)
        if first:
            t = min(t, t_start)  # evaluate the instant t_start even if no event is due
        if not (t < t_stop):
            break

        # Server 2 busy-time accounting over [t_prev, t)
        if servers[1] is not None:
            s2_busy += t - t_prev
        t_prev = t

        s1_trigger = first
        s2_trigger = first
        first = False

        # 1. departures
        for k in range(2):
            sv = servers[k]
            if sv is not None and sv["dep"] <= t:
                sojourn_sum += t - sv["arr"]
                n_dep += 1
                if record:
                    events.append((t, "depart", sv["id"], k + 1))
                servers[k] = None
                if k == 0:
                    s1_trigger = True
                else:
                    s2_trigger = True

        # 2. arrivals at this instant
        while next_arrival() <= t:
            if fixed_arr is not None:
                a, cid = arr_list[arr_pos]
                arr_pos += 1
            else:
                a, cid = sim_next[0], sim_id[0]
                sim_id[0] += 1
                sim_next[0] = a + rng.exponential(1.0 / rate)
            n_sys = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            else:
                queue.append([a, cid])
                if record:
                    events.append((t, "arrive", cid, None))
                s1_trigger = True
                s2_trigger = True

        # 3. starts: Server 1, then Server 2
        if s1_trigger and servers[0] is None and queue:
            start_service(0, t)
        if s2_trigger and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(1, t)

    # tail of the window for Server 2 busy time
    if servers[1] is not None and t_stop > t_prev:
        s2_busy += t_stop - t_prev

    width = t_stop - t_start
    y1 = sojourn_sum / n_dep if n_dep > 0 else float("nan")
    y2 = s2_busy / width if width > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        out["events"] = events
        st_servers = []
        st_srv_ids = []
        for k in range(2):
            sv = servers[k]
            if sv is None:
                st_servers.append(None)
                st_srv_ids.append(None)
            else:
                st_servers.append({"arr": sv["arr"], "elapsed": t_stop - sv["start"],
                                   "total": sv["total"]})
                st_srv_ids.append(sv["id"])
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": st_servers,
            "ids": {"queue": [c for _, c in queue], "servers": st_srv_ids},
        }
    return out
