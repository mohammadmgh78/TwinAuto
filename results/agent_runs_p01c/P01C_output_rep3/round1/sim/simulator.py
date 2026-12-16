"""Discrete-event simulator of the two-server help desk (System description in CLAUDE.md).

Logic implemented:
- capacity 8 in system (waiting + in service); arrival with N >= 8 balks (balk event, no arrive)
- single FCFS queue
- dispatch rule after every admitted arrival and every departure:
    1. Server 1 idle and queue non-empty -> S1 starts the front customer
    2. then Server 2 idle and number waiting >= 5 -> S2 starts the front customer
- same-instant order: departures first (S1 before S2), each followed by dispatch;
  then arrivals in arrival order, each followed by dispatch
- service requirement assigned at service start (fixed list first, then lognormal draws)
- in-service customer with unknown total: total ~ lognormal | total > elapsed
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

CAPACITY = 8
S2_THRESHOLD = 5


def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_conditional_total(rng, mu, sigma, e):
    """Total ~ lognormal(mu, sigma) conditional on total > e.
    U ~ Uniform(F(e), 1), total = F^-1(U). Computed via the survival side for
    numerical stability: 1 - U = S(e) * (1 - u), u ~ Uniform(0, 1)."""
    if e <= 0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    s_e = float(ndtr(-z_e))               # S(e) = 1 - F(e)
    u = rng.random()
    v = s_e * (1.0 - u)                    # = 1 - U, in (0, S(e)]
    if v <= 0.0 or s_e <= 0.0:
        return float(e)
    z = -float(ndtri(v))                   # F^-1(U) on the normal scale
    total = math.exp(mu + sigma * z)
    return float(max(total, e))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service"]["mu"])
    sigma = float(params["service"]["sigma"])
    rates = params["arrival_rates"]
    lam = float(rates[int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    # ---------------- initial state ----------------
    ids = state.get("ids") if isinstance(state, dict) else None
    q_times = list(state.get("queue") or [])
    if ids and ids.get("queue") is not None:
        q_ids = list(ids["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_times))]
    queue = [(float(a), cid) for a, cid in zip(q_times, q_ids)]

    srv_in = list(state.get("servers") or [None, None])
    while len(srv_in) < 2:
        srv_in.append(None)
    if ids and ids.get("servers") is not None:
        srv_ids = list(ids["servers"])
    else:
        srv_ids = [-100, -101]

    # server record: dict(arr, id, start, total, dep)  (start = time service started, rel. period)
    servers = [None, None]
    for k in range(2):
        s = srv_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_conditional_total(rng, mu, sigma, e)
        tot = float(tot)
        rem = max(tot - e, 0.0)
        cid = srv_ids[k] if srv_ids[k] is not None else (-100 - k)
        servers[k] = {"arr": float(s["arr"]), "id": cid, "start": t_start - e,
                      "total": tot, "dep": t_start + rem}

    # ---------------- arrivals ----------------
    fa = fixed.get("arrivals")
    if fa is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fa)
                    if t_start <= float(a) < t_stop]
    else:
        arrivals = []
        if lam > 0 and t_stop > t_start:
            n = rng.poisson(lam * (t_stop - t_start))
            times = np.sort(rng.uniform(t_start, t_stop, size=n))
            arrivals = [(float(a), i) for i, a in enumerate(times)]

    fs = fixed.get("service")
    svc_list = list(fs) if fs is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(svc_list):
            v = float(svc_list[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    events = []
    depart_tis = []
    n_balk = 0
    s2_busy = 0.0

    def start(k, t):
        a, cid = queue.pop(0)
        tot = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": tot, "dep": t + tot}
        if record:
            events.append((t, "start", cid, k + 1))

    def dispatch(t):
        if servers[0] is None and len(queue) > 0:
            start(0, t)
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    ai = 0
    while True:
        # earliest departure (S1 before S2 on ties)
        dk = None
        for k in range(2):
            if servers[k] is not None and (dk is None or servers[k]["dep"] < servers[dk]["dep"]):
                dk = k
        t_dep = servers[dk]["dep"] if dk is not None else math.inf
        t_arr = arrivals[ai][0] if ai < len(arrivals) else math.inf

        if t_dep <= t_arr:
            t = t_dep
            if not (t < t_stop):
                break
            s = servers[dk]
            if dk == 1:
                s2_busy += t - max(s["start"], t_start)
            depart_tis.append(t - s["arr"])
            servers[dk] = None
            if record:
                events.append((t, "depart", s["id"], dk + 1))
            dispatch(t)
        else:
            t = t_arr
            if not (t < t_stop):
                break
            cid = arrivals[ai][1]
            ai += 1
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            else:
                queue.append((t, cid))
                if record:
                    events.append((t, "arrive", cid, None))
                dispatch(t)

    # Server 2 still busy at t_stop
    if servers[1] is not None:
        s2_busy += t_stop - max(servers[1]["start"], t_start)

    width = t_stop - t_start
    y1 = float(np.mean(depart_tis)) if depart_tis else float("nan")
    y2 = float(s2_busy / width) if width > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        out["events"] = events
        end_servers = []
        end_srv_ids = []
        for k in range(2):
            s = servers[k]
            if s is None:
                end_servers.append(None)
                end_srv_ids.append(None)
            else:
                end_servers.append({"arr": s["arr"], "elapsed": t_stop - s["start"],
                                    "total": s["total"]})
                end_srv_ids.append(s["id"])
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [c for _, c in queue], "servers": end_srv_ids},
        }
    return out
