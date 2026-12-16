"""Discrete-event simulator of the two-server help desk (see CLAUDE.md, System description).

Logic implemented:
- Capacity 8 (queue + in service). An arrival that finds 8 in system balks.
- FCFS single queue; any start takes the front of the queue.
- Server 1: checked after each join and after each Server 1 departure; starts
  front customer if idle and queue non-empty.
- Server 2 (overflow): checked after each join (after the Server 1 check) and
  after each Server 2 departure; starts front customer (at most one per check)
  if idle and at least 4 customers are waiting in the queue.
- Same-instant order: departures first (Server 1 before Server 2, each followed
  by its own server's check), then arrivals in arrival order, each fully.
- Non-preemptive service; requirement drawn at service start (lognormal).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
S2_THRESHOLD = 4

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_total_given_elapsed(rng, mu, sigma, e):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > e."""
    if e <= 0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    q = float(ndtr(-z_e))  # P(S > e)
    if q <= 0.0:
        return float(e)
    v = rng.uniform() * q  # uniform on (0, q) of survival probability
    v = min(max(v, 1e-300), q)
    z = -float(ndtri(v))
    return max(float(math.exp(mu + sigma * z)), float(e))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service"]["mu"])
    sigma = float(params["service"]["sigma"])
    rate = float(params["arrival"]["rate_per_min"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    events = []
    INF = math.inf

    # ---------- initial state ----------
    ids = state.get("ids") if isinstance(state, dict) else None
    q_times = list(state.get("queue", []) or [])
    if ids and ids.get("queue") is not None:
        q_ids = list(ids["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_times))]
    queue = [[float(a), cid] for a, cid in zip(q_times, q_ids)]

    srv_in = list(state.get("servers", [None, None]) or [None, None])
    while len(srv_in) < 2:
        srv_in.append(None)
    if ids and ids.get("servers") is not None:
        s_ids = list(ids["servers"])
    else:
        s_ids = [-100, -101]

    # server record: dict(arr, id, start, total, dep) or None
    servers = [None, None]
    for k in range(2):
        s = srv_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_total_given_elapsed(rng, mu, sigma, e)
        tot = float(tot)
        rem = max(tot - e, 0.0)
        servers[k] = {
            "arr": float(s["arr"]),
            "id": s_ids[k] if k < len(s_ids) and s_ids[k] is not None else (-100 - k),
            "start": t_start - e,
            "total": tot,
            "dep": t_start + rem,
        }

    # ---------- inputs ----------
    fixed_service = fixed.get("service")
    svc_list = list(fixed_service) if fixed_service is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_list):
            v = float(svc_list[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if float(a) >= t_start and float(a) < t_stop]
        arrivals.sort(key=lambda x: (x[0], x[1]))
        arr_iter = iter(arrivals)

        def next_arrival():
            return next(arr_iter, None)
    else:
        sim_state = {"t": t_start, "n": 0}

        def next_arrival():
            if rate <= 0:
                return None
            sim_state["t"] += rng.exponential(1.0 / rate)
            if sim_state["t"] >= t_stop:
                return None
            cid = sim_state["n"]
            sim_state["n"] += 1
            return (sim_state["t"], cid)

    # ---------- statistics ----------
    sojourns = []
    n_balk = 0
    s2_busy = 0.0

    def start(k, t):
        a, cid = queue.pop(0)
        sv = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": sv, "dep": t + sv}
        if record:
            events.append((t, "start", cid, k + 1))

    def check_s1(t):
        if servers[0] is None and queue:
            start(0, t)

    def check_s2(t):
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    def depart(k, t):
        nonlocal s2_busy
        s = servers[k]
        servers[k] = None
        sojourns.append(t - s["arr"])
        if k == 1:
            s2_busy += t - max(s["start"], t_start)
        if record:
            events.append((t, "depart", s["id"], k + 1))
        if k == 0:
            check_s1(t)
        else:
            check_s2(t)

    # ---------- event loop ----------
    nxt = next_arrival()
    while True:
        d1 = servers[0]["dep"] if servers[0] is not None else INF
        d2 = servers[1]["dep"] if servers[1] is not None else INF
        ta = nxt[0] if nxt is not None else INF
        t = min(d1, d2, ta)
        if t >= t_stop or t == INF:
            break
        if d1 <= ta and d1 <= d2:
            depart(0, d1)
        elif d2 <= ta:
            depart(1, d2)
        else:
            ta, cid = nxt
            n_sys = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((ta, "balk", cid, None))
            else:
                queue.append([ta, cid])
                if record:
                    events.append((ta, "arrive", cid, None))
                check_s1(ta)
                check_s2(ta)
            nxt = next_arrival()

    # Server 2 busy time up to t_stop for a customer still in service
    if servers[1] is not None:
        s2_busy += t_stop - max(servers[1]["start"], t_start)

    width = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = float(s2_busy / width) if width > 0 else 0.0
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_servers = []
        end_sids = []
        for k in range(2):
            s = servers[k]
            if s is None:
                end_servers.append(None)
                end_sids.append(None)
            else:
                end_servers.append({
                    "arr": s["arr"],
                    "elapsed": t_stop - s["start"],
                    "total": s["total"],
                })
                end_sids.append(s["id"])
        out["events"] = events
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [c for _, c in queue], "servers": end_sids},
        }
    return out
