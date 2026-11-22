"""Discrete-event simulator of the help desk (one FCFS queue, Server 1 + overflow Server 2).

Logic (System description in CLAUDE.md):
  * capacity 8 in system (waiting + in service); an arrival finding 8 balks.
  * Server 1 starts the head of the queue whenever it is idle and the queue is non-empty.
  * Server 2 starts the head of the queue only if it is idle and >= 3 are waiting (round-1 correction; description said 5);
    checked only when Server 2 finishes a service or when a customer joins the queue.
  * Same instant: departures, then arrivals (balk check, join), then starts
    (Server 1 first, then Server 2 with the queue counted after Server 1 took its customer).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtri, ndtr

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

CAPACITY = 8
S2_THRESHOLD = 3  # corrected from 5 per feedback/round1.md


def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_service_given_elapsed(rng, mu, sigma, e):
    """Draw S ~ lognormal(mu, sigma) conditioned on S > e; return S."""
    if e <= 0:
        return _draw_service(rng, mu, sigma)
    z0 = (math.log(e) - mu) / sigma
    # sample in the upper tail using the survival function for stability
    tail = float(ndtr(-z0))  # P(Z > z0)
    if tail <= 0.0:
        # extremely deep tail: fall back to tiny exponential-like excess
        return e * (1.0 + 1e-9)
    u = 1.0 - rng.random()  # (0, 1]
    z = -float(ndtri(u * tail))  # Z > z0
    if not np.isfinite(z) or z < z0:
        z = z0
    s = math.exp(mu + sigma * z)
    return max(s, e)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = params["service_lognorm"]["mu"]
    sigma = params["service_lognorm"]["sigma"]
    capacity = int(params.get("capacity", CAPACITY))
    s2_thr = int(params.get("s2_threshold", S2_THRESHOLD))
    rate = float(params["arrival_rates"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    # ---------------- initial state ----------------
    ids = state.get("ids") if isinstance(state, dict) else None
    q_arr = [float(a) for a in state.get("queue", [])]
    if ids and ids.get("queue") is not None:
        q_ids = list(ids["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_arr))]
    queue = list(zip(q_arr, q_ids))  # (arrival time, id)

    default_srv_ids = [-100, -101]
    servers = [None, None]  # dict: arr, id, start (service start time), total, dep
    for k in range(2):
        s = state["servers"][k] if state.get("servers") else None
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_service_given_elapsed(rng, mu, sigma, e)
        tot = float(tot)
        rem = max(tot - e, 0.0)
        if ids and ids.get("servers") is not None and ids["servers"][k] is not None:
            cid = ids["servers"][k]
        else:
            cid = default_srv_ids[k]
        servers[k] = {"arr": float(s["arr"]), "id": cid, "start": t_start - e,
                      "total": tot, "dep": t_start + rem}

    # ---------------- arrival stream ----------------
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if t_start <= float(a) < t_stop]
    else:
        arrivals = []
        if rate > 0:
            t = t_start
            i = 0
            while True:
                t += rng.exponential(1.0 / rate)
                if t >= t_stop:
                    break
                arrivals.append((t, i))
                i += 1
    a_idx = 0

    fixed_srv = fixed.get("service")
    fixed_srv = list(fixed_srv) if fixed_srv is not None else []
    srv_idx = 0

    def next_service():
        nonlocal srv_idx
        if srv_idx < len(fixed_srv):
            v = float(fixed_srv[srv_idx])
            srv_idx += 1
            return v
        srv_idx += 1
        return _draw_service(rng, mu, sigma)

    # ---------------- outputs ----------------
    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0
    s2_busy_since = t_start if servers[1] is not None else None

    def start(k, t):
        a, cid = queue.pop(0)
        tot = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": tot, "dep": t + tot}
        if record:
            events.append((t, "start", cid, k + 1))

    first_instant = True
    while True:
        cand = []
        for k in range(2):
            if servers[k] is not None:
                cand.append(servers[k]["dep"])
        if a_idx < len(arrivals):
            cand.append(arrivals[a_idx][0])
        t = min(cand) if cand else math.inf
        if first_instant:
            # the state at t_start may be mid-instant: always run the t_start instant
            t = t_start
        if t >= t_stop:
            break

        trig1 = first_instant
        trig2 = first_instant
        first_instant = False

        # 1. departures
        for k in range(2):
            s = servers[k]
            if s is not None and s["dep"] <= t:
                sojourns.append(t - s["arr"])
                if record:
                    events.append((t, "depart", s["id"], k + 1))
                if k == 1:
                    s2_busy += t - s2_busy_since
                    s2_busy_since = None
                    trig2 = True
                else:
                    trig1 = True
                servers[k] = None

        # 2. arrivals
        while a_idx < len(arrivals) and arrivals[a_idx][0] <= t:
            a, cid = arrivals[a_idx]
            a_idx += 1
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= capacity:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            else:
                queue.append((a, cid))
                if record:
                    events.append((t, "arrive", cid, None))
                trig1 = True
                trig2 = True

        # 3. starts
        if trig1 and servers[0] is None and queue:
            start(0, t)
        if trig2 and servers[1] is None and len(queue) >= s2_thr:
            start(1, t)
            s2_busy_since = t

    if s2_busy_since is not None:
        s2_busy += t_stop - s2_busy_since
    width = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = s2_busy / width if width > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_servers = []
        end_ids = []
        for k in range(2):
            s = servers[k]
            if s is None:
                end_servers.append(None)
                end_ids.append(None)
            else:
                end_servers.append({"arr": s["arr"], "elapsed": t_stop - s["start"],
                                    "total": s["total"]})
                end_ids.append(s["id"])
        out["events"] = events
        out["state"] = {"queue": [a for a, _ in queue], "servers": end_servers,
                        "ids": {"queue": [c for _, c in queue], "servers": end_ids}}
    return out
