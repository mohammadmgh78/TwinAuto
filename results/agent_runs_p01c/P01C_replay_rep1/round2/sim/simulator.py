"""Discrete-event simulator of the two-server help desk (System description in CLAUDE.md).

Logic implemented:
- capacity 8 in system (queue + in service); an arrival that finds 8 balks (balk event only);
- one FCFS queue; Server 1 takes the front customer whenever idle and queue non-empty
  (checked when a customer joins the queue and when Server 1 departs);
- Server 2 (overflow) takes the front customer only if idle and >= 3 waiting in queue
  (checked when Server 2 departs, and after Server 1's rule when a customer joins);
- non-preemptive service;
- same-instant order: departures first (Server 1 before Server 2, each followed by that
  server's start rule), then arrivals in order (admission, arrive, S1 rule, S2 rule).
"""
import json
import math
import os

import numpy as np
from scipy.stats import lognorm

CAPACITY = 8
S2_THRESHOLD = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _draw_service(rng, mu, sigma):
    return float(rng.lognormal(mu, sigma))


def _draw_total_given_elapsed(rng, elapsed, mu, sigma):
    """Total service requirement from the lognormal conditioned on total > elapsed."""
    if elapsed <= 0:
        return _draw_service(rng, mu, sigma)
    dist = lognorm(s=sigma, scale=math.exp(mu))
    surv = float(dist.sf(elapsed))
    if surv <= 0.0:
        return float(elapsed)
    v = rng.uniform(0.0, surv)  # survival-probability draw (= inverse transform on [F(e),1])
    if v <= 0.0:
        v = np.nextafter(0.0, 1.0)
    total = float(dist.isf(v))
    return max(total, float(elapsed))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognormal"]["mu"])
    sigma = float(params["service_lognormal"]["sigma"])
    rate = float(params["arrival_rate_per_min"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}

    # ---------- initial state ----------
    ids = state.get("ids") if isinstance(state, dict) else None
    q_times = list(state.get("queue") or [])
    if ids and ids.get("queue") is not None:
        q_ids = list(ids["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_times))]
    queue = [(float(a), cid) for a, cid in zip(q_times, q_ids)]

    srv_in = list(state.get("servers") or [None, None])
    srv_ids = list(ids["servers"]) if ids and ids.get("servers") is not None else [-100, -101]
    # server record: dict(arr, id, start, total, end)
    servers = [None, None]
    for k in range(2):
        s = srv_in[k]
        if s is None:
            continue
        elapsed = float(s.get("elapsed", 0.0) or 0.0)
        total = s.get("total")
        if total is None:
            total = _draw_total_given_elapsed(rng, elapsed, mu, sigma)
        total = float(total)
        start = t_start - elapsed
        servers[k] = {"arr": float(s["arr"]), "id": srv_ids[k], "start": start,
                      "total": total, "end": t_start + (total - elapsed)}

    # ---------- arrivals ----------
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if t_start <= float(a) < t_stop]
    else:
        dur = max(t_stop - t_start, 0.0)
        n = int(rng.poisson(rate * dur)) if dur > 0 and rate > 0 else 0
        times = np.sort(rng.uniform(t_start, t_stop, size=n)) if n else []
        arrivals = [(float(a), i) for i, a in enumerate(times)]

    # ---------- service supply ----------
    fixed_srv = list(fixed.get("service") or [])
    srv_ptr = [0]

    def next_service():
        if srv_ptr[0] < len(fixed_srv):
            v = float(fixed_srv[srv_ptr[0]])
            srv_ptr[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0

    def start(k, t):
        arr, cid = queue.pop(0)
        total = next_service()
        servers[k] = {"arr": arr, "id": cid, "start": t, "total": total, "end": t + total}
        events.append((t, "start", cid, k + 1))

    def s1_rule(t):
        if servers[0] is None and queue:
            start(0, t)

    def s2_rule(t):
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    def n_in_system():
        return len(queue) + sum(1 for s in servers if s is not None)

    ai = 0
    while True:
        # next departure (Server 1 before Server 2 at ties)
        dep_k, dep_t = None, math.inf
        for k in range(2):
            if servers[k] is not None and servers[k]["end"] < dep_t:
                dep_k, dep_t = k, servers[k]["end"]
        arr_t = arrivals[ai][0] if ai < len(arrivals) else math.inf
        if dep_t <= arr_t:
            t = dep_t
            if not (t < t_stop):
                break
            s = servers[dep_k]
            events.append((t, "depart", s["id"], dep_k + 1))
            sojourns.append(t - s["arr"])
            if dep_k == 1:
                s2_busy += t - max(s["start"], t_start)
            servers[dep_k] = None
            if dep_k == 0:
                s1_rule(t)
            else:
                s2_rule(t)
        else:
            t = arr_t
            if not (t < t_stop):
                break
            cid = arrivals[ai][1]
            ai += 1
            if n_in_system() >= CAPACITY:
                n_balk += 1
                events.append((t, "balk", cid, None))
                continue
            events.append((t, "arrive", cid, None))
            queue.append((t, cid))
            s1_rule(t)
            s2_rule(t)

    # Server 2 still busy at t_stop
    if servers[1] is not None:
        s2_busy += t_stop - max(servers[1]["start"], t_start)

    win = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = s2_busy / win if win > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_servers = []
        for k in range(2):
            s = servers[k]
            if s is None:
                end_servers.append(None)
            else:
                end_servers.append({"arr": s["arr"], "elapsed": t_stop - s["start"],
                                    "total": s["total"]})
        out["events"] = events
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [c for _, c in queue],
                    "servers": [s["id"] if s is not None else None for s in servers]},
        }
    return out
