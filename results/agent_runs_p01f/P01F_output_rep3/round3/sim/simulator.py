"""Discrete-event simulator of the help desk (one FCFS queue, Server 1 + overflow Server 2).

Logic implemented exactly as in the System description (CLAUDE.md):
  * capacity 8 in system (waiting + in service); an arrival finding 8 balks;
  * one FCFS queue, non-preemptive service;
  * Server 1 starts the head of the queue whenever idle and the queue is non-empty;
  * Server 2 starts the head of the queue only if idle and >= S2_THRESHOLD
    (stated 5; 4 after round-1 feedback; 3 after round-2 feedback) are waiting
    (after Server 1 has taken its customer); this check is made only when
    Server 2 finishes a service or when a customer joins the queue;
  * same-instant order: departures, then arrivals (balk check / join), then starts
    (Server 1 first, then Server 2).
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm, truncnorm

CAPACITY = 8
# Round 2 change: the System description says Server 2 needs >= 5 waiting.
# feedback/round1.md (lines 13-18, 24-27) shows y2 underpredicted (mean PIT
# 0.65-0.71) and y1 overpredicted (mean PIT 0.23-0.30) in every configuration,
# with "Logic" carrying ~0.9 of the importance -> Server 2 starts more readily
# than stated. Lowered to the smallest change consistent with that: >= 4 waiting.
# Round 3 change: feedback/round2.md (lines 13-18, 24-27) shows the same bias,
# reduced but still present (y1 mean PIT 0.27-0.36, y2 0.58-0.63, Logic ~0.83).
# Lowered one more step: >= 3 waiting.
S2_THRESHOLD = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None


def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_service_given_elapsed(rng, mu, sigma, e):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > e."""
    if e <= 0:
        return _draw_service(rng, mu, sigma)
    a = (math.log(e) - mu) / sigma
    p = norm.sf(a)
    if p > 1e-12:
        u = rng.uniform()
        z = norm.isf(u * p)  # uniform on (a, inf) in probability
    else:
        z = float(truncnorm.rvs(a, np.inf, random_state=rng))
    s = math.exp(mu + sigma * z)
    return max(s, e)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognorm"]["mu"])
    sigma = float(params["service_lognorm"]["sigma"])
    rate = float(params["arrival_rate"][int(period)])
    fixed = fixed or {}
    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---------------- initial state ----------------
    ids = state.get("ids") or {}
    q_in = list(state.get("queue") or [])
    q_ids = ids.get("queue")
    if q_ids is None or len(q_ids) != len(q_in):
        q_ids = [-(i + 1) for i in range(len(q_in))]
    queue = [(float(a), cid) for a, cid in zip(q_in, q_ids)]  # (arr, id)

    srv_in = list(state.get("servers") or [None, None])
    while len(srv_in) < 2:
        srv_in.append(None)
    srv_ids = ids.get("servers")
    if srv_ids is None or len(srv_ids) != 2:
        srv_ids = [-100, -101]
    # server: dict(arr, id, start, total, dep) ; start = time service began (period clock)
    servers = [None, None]
    for k in range(2):
        s = srv_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_service_given_elapsed(rng, mu, sigma, e)
        tot = float(tot)
        start = t_start - e
        cid = srv_ids[k] if srv_ids[k] is not None else (-100 - k)
        servers[k] = {"arr": float(s["arr"]), "id": cid, "start": start,
                      "total": tot, "dep": t_start + max(tot - e, 0.0)}

    # ---------------- arrivals ----------------
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if t_start <= float(a) < t_stop]
        arrivals.sort(key=lambda x: x[0])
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

    fixed_srv = fixed.get("service")
    fixed_srv = list(fixed_srv) if fixed_srv is not None else []
    srv_idx = [0]

    def next_service():
        if srv_idx[0] < len(fixed_srv):
            v = float(fixed_srv[srv_idx[0]])
            srv_idx[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    events = []
    n_balk = 0
    sojourns = []
    s2_busy = 0.0

    def start_service(k, t):
        arr, cid = queue.pop(0)
        S = next_service()
        servers[k] = {"arr": arr, "id": cid, "start": t, "total": S, "dep": t + S}
        if record:
            events.append((t, "start", cid, k + 1))

    # S2 busy time already in progress at t_start is counted from t_start onwards
    ai = 0
    while True:
        cand = []
        if ai < len(arrivals):
            cand.append(arrivals[ai][0])
        for k in range(2):
            if servers[k] is not None:
                cand.append(servers[k]["dep"])
        if not cand:
            break
        t = min(cand)
        if t >= t_stop:
            break

        s2_trigger = False
        joined = False
        # 1. departures
        for k in range(2):
            sv = servers[k]
            if sv is not None and sv["dep"] <= t:
                sojourns.append(sv["dep"] - sv["arr"])
                if record:
                    events.append((sv["dep"], "depart", sv["id"], k + 1))
                if k == 1:
                    s2_busy += sv["dep"] - max(sv["start"], t_start)
                    s2_trigger = True
                servers[k] = None
        # 2. arrivals at this instant
        while ai < len(arrivals) and arrivals[ai][0] <= t:
            a, cid = arrivals[ai]
            ai += 1
            n_sys = len(queue) + sum(1 for sv in servers if sv is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((a, "balk", cid, None))
            else:
                queue.append((a, cid))
                joined = True
                if record:
                    events.append((a, "arrive", cid, None))
        if joined:
            s2_trigger = True
        # 3. starts: Server 1 first, then Server 2
        if servers[0] is None and queue:
            start_service(0, t)
        if s2_trigger and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(1, t)

    # S2 busy time of the customer still in service at t_stop
    if servers[1] is not None:
        s2_busy += t_stop - max(servers[1]["start"], t_start)

    width = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = float(s2_busy / width) if width > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        out["events"] = events
        end_servers = []
        end_srv_ids = []
        for k in range(2):
            sv = servers[k]
            if sv is None:
                end_servers.append(None)
                end_srv_ids.append(None)
            else:
                end_servers.append({"arr": sv["arr"],
                                    "elapsed": t_stop - sv["start"],
                                    "total": sv["total"]})
                end_srv_ids.append(sv["id"])
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [c for _, c in queue], "servers": end_srv_ids},
        }
    return out
