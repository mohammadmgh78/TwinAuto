"""Discrete-event simulator of the help desk (one FCFS queue, Server 1 + overflow Server 2).

Logic implemented exactly as in the System description of CLAUDE.md:
  * capacity 8 in system (waiting + in service); an arrival finding 8 balks.
  * Server 1 starts the head of the queue when idle and queue non-empty; checked
    when a customer joins the queue and when Server 1 finishes a service.
  * Server 2 starts the head of the queue only if idle and >= 3 are waiting (description said 5; corrected per round-1 feedback)
    (including the one it takes; after Server 1 has taken its customer); checked
    only when Server 2 finishes a service or when a customer joins the queue.
  * Same-instant order: departures, then arrivals (balk check, join), then
    starts (Server 1 first, then Server 2).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
S2_THRESHOLD = 3  # changed from 5 after feedback/round1.md (L4 table)

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None
try:
    with open(os.path.join(_HERE, "params.json"), "r") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None


# ----------------------------------------------------------------------------
# input-model samplers
# ----------------------------------------------------------------------------
def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_service_given_elapsed(rng, mu, sigma, e):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > e."""
    if e is None or e <= 0.0:
        return _draw_service(rng, mu, sigma)
    a = (math.log(e) - mu) / sigma
    # survival prob of the truncation point; sample uniformly in the upper tail
    u = rng.random()
    if a < 0:
        lo = float(ndtr(a))  # P(Z <= a)
        z = float(ndtri(lo + u * (1.0 - lo)))
    else:
        tail = float(ndtr(-a))  # P(Z > a)
        if tail > 0.0:
            z = -float(ndtri(tail * (1.0 - u)))  # Z > a
        else:
            z = a + (-math.log(1.0 - u)) / a  # exponential tail approximation
    if not math.isfinite(z) or z < a:
        z = a
    s = math.exp(mu + sigma * z)
    return max(s, e)


# ----------------------------------------------------------------------------
# main entry point
# ----------------------------------------------------------------------------
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("no parameters: sim/params.json missing and params=None")
    mu = float(params["service"]["mu"])
    sigma = float(params["service"]["sigma"])
    rate = float(params["arrival_rates"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    state = state or {"queue": [], "servers": [None, None]}

    # ---------------- initial state ----------------
    ids = state.get("ids") or {}
    q_arr = list(state.get("queue") or [])
    q_ids = list(ids.get("queue") or [-(i + 1) for i in range(len(q_arr))])
    srv_ids = list(ids.get("servers") or [-100, -101])
    queue = [(float(a), cid) for a, cid in zip(q_arr, q_ids)]  # (arrival time, id)

    servers = [None, None]  # each: dict(arr, id, start, total, end)
    in_servers = list(state.get("servers") or [None, None])
    for k in range(2):
        s = in_servers[k] if k < len(in_servers) else None
        if s is None:
            continue
        e = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_service_given_elapsed(rng, mu, sigma, e)
        tot = float(tot)
        start = t_start - e
        end = t_start + max(tot - e, 0.0)
        servers[k] = {"arr": float(s["arr"]), "id": srv_ids[k], "start": start,
                      "total": tot, "end": end}

    # ---------------- inputs ----------------
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if t_start <= float(a) < t_stop]
    else:
        arrivals = []
        t = t_start
        if rate > 0:
            while True:
                t += rng.exponential(1.0 / rate)
                if t >= t_stop:
                    break
                arrivals.append((t, len(arrivals)))
    fixed_srv = list(fixed.get("service") or [])
    srv_pos = [0]

    def next_service():
        if srv_pos[0] < len(fixed_srv):
            v = float(fixed_srv[srv_pos[0]])
            srv_pos[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    # ---------------- bookkeeping ----------------
    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0

    def start_service(k, t):
        a, cid = queue.pop(0)
        tot = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": tot, "end": t + tot}
        if record:
            events.append((t, "start", cid, k + 1))

    ai = 0
    while True:
        cand = []
        for k in range(2):
            if servers[k] is not None:
                cand.append(servers[k]["end"])
        if ai < len(arrivals):
            cand.append(arrivals[ai][0])
        if not cand:
            break
        t = min(cand)
        if t >= t_stop:
            break

        trig1 = False
        trig2 = False
        # 1. departures (Server 1 before Server 2)
        for k in range(2):
            s = servers[k]
            if s is not None and s["end"] <= t:
                sojourns.append(t - s["arr"])
                if record:
                    events.append((t, "depart", s["id"], k + 1))
                if k == 1:
                    s2_busy += t - max(s["start"], t_start)
                servers[k] = None
                if k == 0:
                    trig1 = True
                else:
                    trig2 = True
        # 2. arrivals at this instant
        while ai < len(arrivals) and arrivals[ai][0] <= t:
            a, cid = arrivals[ai]
            ai += 1
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            else:
                queue.append((a, cid))
                if record:
                    events.append((t, "arrive", cid, None))
                trig1 = True
                trig2 = True
        # 3. starts: Server 1, then Server 2
        if trig1 and servers[0] is None and queue:
            start_service(0, t)
        if trig2 and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(1, t)

    # Server 2 busy time of a customer still in service at t_stop
    if servers[1] is not None:
        s2_busy += t_stop - max(servers[1]["start"], t_start)

    width = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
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
            "ids": {"queue": [cid for _, cid in queue], "servers": end_srv_ids},
        }
    return out
