"""Discrete-event simulator of the call centre (three agents, Premium / Standard queues).

Implements the *Logic* and *Input models* of the System description in CLAUDE.md.
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0          # minutes in a period
N_AGENTS = 3
STD_WAIT_BASE = 5.0        # minutes; rule 1 of "Agent becomes free": w >= 5 - 0.5 * n_S
STD_WAIT_SLOPE = 0.5

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
with open(_PARAMS_PATH, "r", encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _draw_service(rng, mu, sigma):
    """Full service requirement X = exp(mu + sigma * Z), Z standard normal from rng."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_remaining(e, rng, mu, sigma):
    """Remaining service time of a customer with elapsed service e (System description, input model 3).

    X is lognormal(mu, sigma) conditioned on X > e. With F the lognormal CDF,
    V ~ U[0,1), U = F(e) + (1 - F(e)) * V, X = F^{-1}(U), remaining = X - e.
    """
    if e > 0:
        F = float(ndtr((math.log(e) - mu) / sigma))
    else:
        F = 0.0
    if F >= 1.0:              # F(e) equals 1 in floating point
        return 0.0
    V = rng.random()
    U = F + (1.0 - F) * V
    if U >= 1.0:              # guard against rounding to exactly 1 (F^{-1}(1) is infinite)
        U = math.nextafter(1.0, 0.0)
    X = math.exp(mu + sigma * float(ndtri(U)))
    return max(X - e, 0.0)


def _sim_arrivals(rate, t_start, rng):
    """Poisson arrivals with constant `rate` (per minute) in [t_start, PERIOD_LEN)."""
    times = []
    if rate <= 0:
        return times
    t = t_start
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= PERIOD_LEN:
            break
        times.append(t)
    return times


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["lognormal_mu"])                       # service: ln X ~ N(mu, sigma)
    sigma = float(params["lognormal_sigma"])
    lam_p = float(params["arrival_rate_premium"][int(period)])
    lam_s = float(params["arrival_rate_standard"][int(period)])

    fixed = fixed or {}
    fx_p = fixed.get("arrivals_premium")
    fx_s = fixed.get("arrivals_standard")
    fx_svc = fixed.get("service")
    svc_list = list(fx_svc) if fx_svc is not None else None
    svc_idx = [0]

    t_start = float(t_start)
    t_stop = float(t_stop)

    events = [] if record else None
    seq = [0]

    def next_seq():
        seq[0] += 1
        return seq[0]

    # ------------------------------------------------------------------ state
    queue_in = state.get("queue") or []
    servers_in = state.get("servers") or [None] * N_AGENTS
    ids_in = state.get("ids")
    if ids_in is None:
        q_ids = [-(i + 1) for i in range(len(queue_in))]
        s_ids = [(-100 - k) if servers_in[k] is not None else None for k in range(N_AGENTS)]
    else:
        q_ids = list(ids_in["queue"])
        s_ids = list(ids_in["servers"])

    qP = deque()
    qS = deque()
    for i, c in enumerate(queue_in):
        cust = {"id": q_ids[i], "cls": c["cls"], "arr": float(c["arr"]), "seq": next_seq()}
        (qP if cust["cls"] == "P" else qS).append(cust)

    # agents[k] is None (idle) or dict with id, cls, arr, start, end, total.
    # start is the (absolute, period-relative) time service began, so elapsed = t - start.
    agents = [None] * N_AGENTS
    for k in range(N_AGENTS):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s["elapsed"])
        if s.get("total") is not None:
            total = float(s["total"])
            remaining = total - e
            if remaining < 0:          # cannot happen for consistent input; depart at t_start
                remaining = 0.0
        else:
            remaining = _draw_remaining(e, rng, mu, sigma)  # lognormal conditioned on X > e
            total = e + remaining
        agents[k] = {
            "id": s_ids[k],
            "cls": s["cls"],
            "arr": float(s["arr"]),
            "start": t_start - e,
            "end": t_start + remaining,
            "total": total,
        }

    # -------------------------------------------------------------- arrivals
    # Build the list of arrivals (time, cls, id) that are processed from t_start on.
    if fx_p is not None and fx_s is not None:
        whole = [(float(t), 0, "P") for t in fx_p] + [(float(t), 1, "S") for t in fx_s]
        whole.sort(key=lambda x: (x[0], x[1]))
        arrivals = [(t, cls, idx) for idx, (t, _, cls) in enumerate(whole) if t >= t_start]
    else:
        p_times = [float(t) for t in fx_p] if fx_p is not None else _sim_arrivals(lam_p, t_start, rng)
        s_times = [float(t) for t in fx_s] if fx_s is not None else _sim_arrivals(lam_s, t_start, rng)
        merged = [(t, 0, "P") for t in p_times if t >= t_start] + \
                 [(t, 1, "S") for t in s_times if t >= t_start]
        merged.sort(key=lambda x: (x[0], x[1]))
        arrivals = [(t, cls, idx) for idx, (t, _, cls) in enumerate(merged)]

    # --------------------------------------------------------------- helpers
    waits_p = []
    waits_s = []

    def next_service():
        if svc_list is not None and svc_idx[0] < len(svc_list):
            v = float(svc_list[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    def start_service(cust, k, t):
        s = next_service()
        agents[k] = {
            "id": cust["id"],
            "cls": cust["cls"],
            "arr": cust["arr"],
            "start": t,
            "end": t + s,
            "total": s,
        }
        wait = t - cust["arr"]
        if cust["cls"] == "P":
            waits_p.append(wait)
        else:
            waits_s.append(wait)
        if record:
            events.append((t, "start", cust["id"], k + 1, cust["cls"]))

    def agent_becomes_free(k, t):
        """Apply the 'Agent becomes free' rules for agent k at time t."""
        # Rule 1: threshold 5 - 0.5 * n_S, with n_S the Standard customers waiting at t.
        n_s = len(qS)
        if qS and (t - qS[0]["arr"] >= STD_WAIT_BASE - STD_WAIT_SLOPE * n_s):   # rule 1
            cust = qS.popleft()
        elif qP:                                                   # rule 2
            cust = qP.popleft()
        elif qS:                                                   # rule 3
            cust = qS.popleft()
        else:
            return
        start_service(cust, k, t)

    def process_departure(k):
        a = agents[k]
        t = a["end"]
        agents[k] = None
        if record:
            events.append((t, "depart", a["id"], k + 1, a["cls"]))
        agent_becomes_free(k, t)

    def process_arrival(time, cls, cid):
        cust = {"id": cid, "cls": cls, "arr": time, "seq": next_seq()}
        if record:
            events.append((time, "arrive", cid, None, cls))
        idle = None
        for k in range(N_AGENTS):
            if agents[k] is None:
                idle = k
                break
        if idle is not None:
            start_service(cust, idle, time)
        else:
            (qP if cls == "P" else qS).append(cust)

    # ------------------------------------------------------------ main loop
    ai = 0
    n_arr = len(arrivals)
    while True:
        dep_k = None
        dep_t = math.inf
        for k in range(N_AGENTS):
            a = agents[k]
            if a is not None and a["end"] < t_stop and a["end"] < dep_t:
                dep_t = a["end"]
                dep_k = k              # strict '<' keeps the lowest agent number on ties
        arr_t = arrivals[ai][0] if ai < n_arr and arrivals[ai][0] < t_stop else math.inf

        if dep_k is None and arr_t == math.inf:
            break
        if dep_k is not None and dep_t <= arr_t:
            # Departures are processed before arrivals at the same instant.
            process_departure(dep_k)
        else:
            t, cls, cid = arrivals[ai]
            ai += 1
            process_arrival(t, cls, cid)

    y1 = float(np.mean(waits_p)) if waits_p else float("nan")
    y2 = float(np.mean(waits_s)) if waits_s else float("nan")
    out = {"y": (y1, y2)}

    if record:
        in_queue = sorted(list(qP) + list(qS), key=lambda c: (c["arr"], c["seq"]))
        st_queue = [{"arr": c["arr"], "cls": c["cls"]} for c in in_queue]
        st_servers = []
        st_s_ids = []
        for k in range(N_AGENTS):
            a = agents[k]
            if a is None:
                st_servers.append(None)
                st_s_ids.append(None)
            else:
                st_servers.append({
                    "arr": a["arr"],
                    "cls": a["cls"],
                    "elapsed": t_stop - a["start"],
                    "total": a["total"],
                })
                st_s_ids.append(a["id"])
        out["events"] = events
        out["state"] = {
            "queue": st_queue,
            "servers": st_servers,
            "ids": {"queue": [c["id"] for c in in_queue], "servers": st_s_ids},
        }
    return out
