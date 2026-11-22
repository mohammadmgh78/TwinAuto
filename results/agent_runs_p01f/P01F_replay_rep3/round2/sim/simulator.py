"""Discrete-event simulation of the two-server help desk (one FCFS queue).

Logic implemented as stated in the System description of CLAUDE.md:
  * Capacity 8 customers in system (waiting + in service); an arrival finding 8 balks.
  * Server 1 starts the head of the queue when idle and queue non-empty; checked
    when a customer joins the queue and when Server 1 finishes a service.
  * Server 2 (overflow) starts the head of the queue only if idle and >= 3 are
    waiting, counted after Server 1 has taken its customer (stated as 5;
    corrected to 3 after round-1 validation feedback); checked only when Server 2
    finishes a service or when a customer joins the queue.
  * Same-instant order: departures, then arrivals (balk check, join), then starts
    (Server 1 first, then Server 2).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtri, ndtr

CAPACITY = 8
# Round 1 feedback (L4 table): real Server 2 starts at 3 and 4 waiting every time
# (739/739, 153/153) and never at 0-2 waiting -> threshold corrected from 5 to 3.
S2_THRESHOLD = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- input models
def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_service_given_elapsed(rng, mu, sigma, e):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > e."""
    if e <= 0:
        return _draw_service(rng, mu, sigma)
    a = (math.log(e) - mu) / sigma
    tail = float(ndtr(-a))  # P(Z > a)
    u = rng.random()
    if tail > 1e-300:
        p = 1.0 - (1.0 - u) * tail  # uniform on (Phi(a), 1]
        if p < 1.0:
            z = float(ndtri(p))
        else:
            z = a + (-math.log(1.0 - u)) / max(a, 1e-9)
        # fall back on the upper-tail formulation if precision lost
        if not np.isfinite(z) or z < a:
            z = a + (-math.log(max(1.0 - u, 1e-300))) / max(a, 1e-9)
    else:
        # extreme tail: Z - a approximately Exp(rate=a)
        z = a + (-math.log(max(1.0 - u, 1e-300))) / max(a, 1e-9)
    S = math.exp(mu + sigma * z)
    return max(S, e)


# ---------------------------------------------------------------- simulator
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognormal"]["mu"])
    sigma = float(params["service_lognormal"]["sigma"])
    rate = float(params["arrival_rates"][int(period)])
    fixed = fixed or {}
    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---------------- initial state
    ids = state.get("ids") if isinstance(state, dict) else None
    q_times = list(state.get("queue") or [])
    if ids and ids.get("queue") is not None:
        q_ids = list(ids["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_times))]
    queue = [[float(a), cid] for a, cid in zip(q_times, q_ids)]

    servers_in = list(state.get("servers") or [None, None])
    while len(servers_in) < 2:
        servers_in.append(None)
    if ids and ids.get("servers") is not None:
        srv_ids = list(ids["servers"])
    else:
        srv_ids = [-100, -101]

    # each server: None or dict(arr, id, start, total, dep)
    servers = [None, None]
    for k in range(2):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_service_given_elapsed(rng, mu, sigma, e)
        tot = float(tot)
        rem = max(tot - e, 0.0)
        cid = srv_ids[k] if k < len(srv_ids) and srv_ids[k] is not None else (-100 - k)
        servers[k] = {"arr": float(s["arr"]), "id": cid, "start": t_start - e,
                      "total": tot, "dep": t_start + rem}

    # ---------------- arrival stream
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arr) if float(a) >= t_start]
        arr_list.sort(key=lambda x: x[0])
        arr_pos = [0]

        def next_arrival():
            if arr_pos[0] < len(arr_list):
                return arr_list[arr_pos[0]]
            return None

        def pop_arrival():
            arr_pos[0] += 1
    else:
        sim_state = {"t": t_start, "n": 0, "next": None}

        def _gen():
            if rate <= 0:
                sim_state["next"] = None
                return
            sim_state["t"] += rng.exponential(1.0 / rate)
            if sim_state["t"] < t_stop:
                sim_state["next"] = (sim_state["t"], sim_state["n"])
                sim_state["n"] += 1
            else:
                sim_state["next"] = None

        _gen()

        def next_arrival():
            return sim_state["next"]

        def pop_arrival():
            _gen()

    fixed_srv = fixed.get("service")
    srv_list = list(fixed_srv) if fixed_srv is not None else []
    srv_pos = [0]

    def new_service():
        if srv_pos[0] < len(srv_list):
            v = float(srv_list[srv_pos[0]])
            srv_pos[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    # ---------------- outputs
    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0

    def start_service(k, t):
        a, cid = queue.pop(0)
        tot = new_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": tot, "dep": t + tot}
        if record:
            events.append((t, "start", cid, k + 1))

    # ---------------- main loop
    while True:
        cand = []
        for k in range(2):
            if servers[k] is not None:
                cand.append(servers[k]["dep"])
        na = next_arrival()
        if na is not None:
            cand.append(na[0])
        if not cand:
            break
        t = min(cand)
        if t >= t_stop:
            break

        s1_trigger = False
        s2_trigger = False

        # 1. departures (Server 1 then Server 2)
        for k in range(2):
            s = servers[k]
            if s is not None and s["dep"] <= t:
                if k == 1:
                    s2_busy += t - max(s["start"], t_start)
                    s2_trigger = True
                else:
                    s1_trigger = True
                sojourns.append(t - s["arr"])
                if record:
                    events.append((t, "depart", s["id"], k + 1))
                servers[k] = None

        # 2. arrivals at this instant
        while True:
            na = next_arrival()
            if na is None or na[0] > t:
                break
            ta, cid = na
            pop_arrival()
            in_system = len(queue) + sum(1 for s in servers if s is not None)
            if in_system >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((ta, "balk", cid, None))
            else:
                queue.append([ta, cid])
                s1_trigger = True
                s2_trigger = True
                if record:
                    events.append((ta, "arrive", cid, None))

        # 3. starts: Server 1, then Server 2
        if s1_trigger and servers[0] is None and len(queue) > 0:
            start_service(0, t)
        if s2_trigger and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start_service(1, t)

    # ---------------- close the window
    s2 = servers[1]
    if s2 is not None:
        s2_busy += t_stop - max(s2["start"], t_start)
    width = t_stop - t_start
    y2 = s2_busy / width if width > 0 else 0.0
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")

    out = {"y": (y1, float(y2)), "n_balk": int(n_balk)}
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
