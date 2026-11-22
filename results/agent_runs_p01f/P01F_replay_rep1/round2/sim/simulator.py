"""Discrete-event simulation of the two-server help desk (one FCFS queue).

Logic implemented exactly as in the System description of CLAUDE.md:
  * capacity 8 in system (waiting + in service); an arrival finding 8 balks;
  * Server 1 starts the head of the queue when idle and queue non-empty,
    checked when a customer joins the queue and when Server 1 finishes;
  * Server 2 starts the head of the queue only if idle and >= 3 waiting
    (System description says 5; corrected to 3 after round-1 feedback)
    (counted after Server 1 has taken its customer), checked when Server 2
    finishes and when a customer joins the queue;
  * same-instant order: departures, then arrivals (balk check / join),
    then starts (Server 1 first, then Server 2).
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

CAPACITY = 8
# Round 1 feedback (L4 table): real Server 2 always starts with 3 or 4 waiting,
# never with 0-2 -> threshold corrected from 5 to 3 (System description says 5).
S2_THRESHOLD = 3
_EPS_T = 1e-6  # tolerance for matching rounded arrival times to t_start

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None


# ----------------------------------------------------------------------------
# input models
# ----------------------------------------------------------------------------
def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_service_given_elapsed(rng, mu, sigma, elapsed):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > elapsed."""
    if elapsed <= 0:
        return _draw_service(rng, mu, sigma)
    a = (math.log(elapsed) - mu) / sigma
    tail = norm.sf(a)
    v = rng.random()
    if tail <= 0.0:
        # numerically beyond the support of the normal tail: use a tiny excess
        return float(elapsed * (1.0 + 1e-9))
    z = norm.isf(v * tail) if v > 0 else a + 50.0
    s = math.exp(mu + sigma * z)
    return float(max(s, elapsed))


# ----------------------------------------------------------------------------
# simulator
# ----------------------------------------------------------------------------
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognorm"]["mu"])
    sigma = float(params["service_lognorm"]["sigma"])
    rate = float(params["arrival_rate"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    state = state or {"queue": [], "servers": [None, None]}

    # ---- initial state ---------------------------------------------------
    ids = state.get("ids") or {}
    q_arr = [float(a) for a in (state.get("queue") or [])]
    q_ids = list(ids.get("queue") or [-(i + 1) for i in range(len(q_arr))])
    if len(q_ids) != len(q_arr):
        q_ids = [-(i + 1) for i in range(len(q_arr))]
    queue = list(zip(q_arr, q_ids))  # (arrival time, id)

    srv_state = list(state.get("servers") or [None, None]) + [None, None]
    srv_ids = list(ids.get("servers") or [None, None]) + [None, None]
    default_srv_ids = [-100, -101]
    # server: dict(arr, id, start, total, dep) or None
    servers = [None, None]
    for k in range(2):
        s = srv_state[k]
        if s is None:
            continue
        e = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_service_given_elapsed(rng, mu, sigma, e)
        tot = float(tot)
        rem = max(tot - e, 0.0)
        cid = srv_ids[k] if srv_ids[k] is not None else default_srv_ids[k]
        servers[k] = {"arr": float(s["arr"]), "id": cid, "start": t_start - e,
                      "total": tot, "dep": t_start + rem}

    # ---- arrivals ----------------------------------------------------------
    fixed_arr = fixed.get("arrivals")
    arrivals = []  # (time, id)
    if fixed_arr is not None:
        present_ids = {i for i in q_ids if i is not None and i >= 0}
        present_ids |= {servers[k]["id"] for k in range(2)
                        if servers[k] is not None and servers[k]["id"] is not None
                        and servers[k]["id"] >= 0}
        present_arr = [a for a, _ in queue] + [servers[k]["arr"] for k in range(2)
                                                if servers[k] is not None]
        for i, a in enumerate(fixed_arr):
            a = float(a)
            if i in present_ids:
                continue
            if a < t_start - _EPS_T:
                continue
            if a < t_start and any(abs(a - b) <= _EPS_T for b in present_arr):
                continue
            if a >= t_stop:
                continue
            arrivals.append((max(a, t_start), i))
    else:
        if rate > 0:
            t = t_start
            i = 0
            while True:
                t += rng.exponential(1.0 / rate)
                if t >= t_stop:
                    break
                arrivals.append((t, i))
                i += 1

    # ---- service requirements ----------------------------------------------
    fixed_srv = list(fixed.get("service") or [])
    srv_ptr = [0]

    def next_service():
        if srv_ptr[0] < len(fixed_srv) and fixed_srv[srv_ptr[0]] is not None:
            v = float(fixed_srv[srv_ptr[0]])
            srv_ptr[0] += 1
            return v
        srv_ptr[0] += 1
        return _draw_service(rng, mu, sigma)

    # ---- output accumulators -------------------------------------------------
    events = []
    soj = []
    n_balk = 0
    s2_busy = 0.0

    def start(k, t):
        a, cid = queue.pop(0)
        tot = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": tot, "dep": t + tot}
        events.append((t, "start", cid, k + 1))

    ai = 0
    while True:
        cands = [servers[k]["dep"] for k in range(2) if servers[k] is not None]
        if ai < len(arrivals):
            cands.append(arrivals[ai][0])
        if not cands:
            break
        t = min(cands)
        if t >= t_stop:
            break

        trig1 = False
        trig2 = False
        # 1. departures
        for k in range(2):
            s = servers[k]
            if s is not None and s["dep"] <= t:
                events.append((t, "depart", s["id"], k + 1))
                soj.append(t - s["arr"])
                if k == 1:
                    s2_busy += t - max(s["start"], t_start)
                servers[k] = None
                if k == 0:
                    trig1 = True
                else:
                    trig2 = True
        # 2. arrivals
        while ai < len(arrivals) and arrivals[ai][0] <= t:
            _, cid = arrivals[ai]
            ai += 1
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                events.append((t, "balk", cid, None))
                n_balk += 1
            else:
                queue.append((t, cid))
                events.append((t, "arrive", cid, None))
                trig1 = True
                trig2 = True
        # 3. starts
        if trig1 and servers[0] is None and queue:
            start(0, t)
        if trig2 and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    # Server 2 busy time until t_stop for a customer still in service
    if servers[1] is not None:
        s2_busy += t_stop - max(servers[1]["start"], t_start)

    width = t_stop - t_start
    y1 = float(np.mean(soj)) if soj else float("nan")
    y2 = float(s2_busy / width) if width > 0 else 0.0
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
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
        out["events"] = events
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [c for _, c in queue], "servers": end_srv_ids},
        }
    return out
