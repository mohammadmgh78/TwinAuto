"""Discrete-event simulation of the help desk (one FCFS queue, two servers).

Logic implemented as stated in the System description of CLAUDE.md:
  * Capacity 8 in system (queue + in service); an arrival finding 8 balks.
  * Server 1 starts the head of the queue whenever idle and queue non-empty
    (checked when a customer joins and when Server 1 finishes).
  * Server 2 (overflow) starts the head of the queue only if idle and at least
    S2_THRESHOLD (=3) customers are waiting, counted after Server 1 has taken
    its customer (changed 5 -> 3 after round 1 feedback). Checked only when Server 2 finishes or a customer joins.
  * Same-instant order: departures, then arrivals (balk check, join), then
    starts (Server 1 first, then Server 2).
  * The state passed in at t_start is "just before any event at t_start"; the
    start checks for both servers are run at the t_start instant (the state may
    be the one right after a join/finish at that same instant).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtri, ndtr

CAPACITY = 8
S2_THRESHOLD = 3  # round 1 feedback: was 5 in the System description
PERIOD_LEN = 30.0
EPS = 1e-9

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- sampling
def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_remaining(rng, mu, sigma, elapsed):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > elapsed;
    return S - elapsed."""
    if elapsed <= 0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(elapsed) - mu) / sigma
    tail = float(ndtr(-z_e))          # P(Z > z_e)
    u = rng.random()
    if tail <= 0.0:                   # numerically beyond the support's tail
        return 0.0 + 1e-12
    # Z | Z > z_e : Z = -ndtri(v * tail), v in (0, 1]
    v = 1.0 - u                       # in (0, 1]
    z = -float(ndtri(v * tail))
    if z < z_e:
        z = z_e
    s = math.exp(mu + sigma * z)
    return max(s - elapsed, 0.0)


# ---------------------------------------------------------------- main
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognorm_mu"])
    sigma = float(params["service_lognorm_sigma"])
    rate = float(params["arrival_rate_per_min"][int(period)])
    fixed = fixed or {}
    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---------------- initial state
    ids_in = state.get("ids") if isinstance(state, dict) else None
    q_arr = [float(a) for a in (state.get("queue") or [])]
    if ids_in and ids_in.get("queue") is not None:
        q_id = list(ids_in["queue"])
    else:
        q_id = [-(i + 1) for i in range(len(q_arr))]
    queue = list(zip(q_arr, q_id))            # (arrival time, id)

    default_sid = [-100, -101]
    servers = [None, None]   # dict(arr, id, start, total, dep)
    for k in range(2):
        s = (state.get("servers") or [None, None])[k]
        if s is None:
            continue
        if ids_in and ids_in.get("servers") is not None and ids_in["servers"][k] is not None:
            cid = ids_in["servers"][k]
        else:
            cid = default_sid[k]
        el = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is None:
            rem = _draw_remaining(rng, mu, sigma, el)
            tot = el + rem
        else:
            tot = float(tot)
            rem = max(tot - el, 0.0)
        servers[k] = {"arr": float(s["arr"]), "id": cid,
                      "start": t_start - el, "total": tot,
                      "dep": t_start + rem}

    # ---------------- inputs
    fa = fixed.get("arrivals")
    if fa is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fa) if float(a) >= t_start]
        arr_ptr = 0

        def next_arrival():
            nonlocal arr_ptr
            if arr_ptr < len(arr_list):
                return arr_list[arr_ptr]
            return (math.inf, None)

        def pop_arrival():
            nonlocal arr_ptr
            arr_ptr += 1
    else:
        sim_state = {"t": t_start, "n": 0, "next": None}

        def _gen():
            if rate <= 0:
                return (math.inf, None)
            t = sim_state["t"] + rng.exponential(1.0 / rate)
            sim_state["t"] = t
            item = (t, sim_state["n"])
            sim_state["n"] += 1
            return item

        def next_arrival():
            if sim_state["next"] is None:
                sim_state["next"] = _gen() if t_stop > t_start else (math.inf, None)
            return sim_state["next"]

        def pop_arrival():
            sim_state["next"] = None

    fs = fixed.get("service")
    svc_list = [float(x) for x in fs] if fs is not None else []
    svc_ptr = [0]

    def next_service():
        if svc_ptr[0] < len(svc_list):
            v = svc_list[svc_ptr[0]]
            svc_ptr[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    # ---------------- outputs
    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0

    def depart(k, t):
        nonlocal s2_busy
        c = servers[k]
        if t >= t_start:
            sojourns.append(t - c["arr"])
        if k == 1:
            s2_busy += t - max(c["start"], t_start)
        if record:
            events.append((t, "depart", c["id"], k + 1))
        servers[k] = None

    def start(k, t):
        a, cid = queue.pop(0)
        tot = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": tot, "dep": t + tot}
        if record:
            events.append((t, "start", cid, k + 1))

    # ---------------- event loop: one iteration per distinct instant
    first = True
    while True:
        t_arr, _ = next_arrival()
        cands = [t_arr]
        for k in range(2):
            if servers[k] is not None:
                cands.append(servers[k]["dep"])
        t = min(cands)
        if first:
            t = t_start  # process the t_start instant (start checks) first
        if t >= t_stop:
            break

        check1 = first
        check2 = first
        # 1. departures (Server 1 before Server 2 if simultaneous)
        for k in range(2):
            c = servers[k]
            if c is not None and c["dep"] <= t:
                depart(k, t)
                if k == 0:
                    check1 = True
                else:
                    check2 = True
        # 2. arrivals at this instant
        while True:
            ta, cid = next_arrival()
            if ta > t or ta == math.inf:
                break
            pop_arrival()
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((ta, "balk", cid, None))
            else:
                queue.append((ta, cid))
                if record:
                    events.append((ta, "arrive", cid, None))
                check1 = True
                check2 = True
        # 3. starts: Server 1 first, then Server 2
        if check1 and servers[0] is None and queue:
            start(0, t)
        if check2 and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)
        first = False

    # ---------------- close the window
    if servers[1] is not None:
        s2_busy += t_stop - max(servers[1]["start"], t_start)
    win = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = s2_busy / win if win > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        srv_out, srv_ids = [], []
        for k in range(2):
            c = servers[k]
            if c is None:
                srv_out.append(None)
                srv_ids.append(None)
            else:
                srv_out.append({"arr": c["arr"], "elapsed": t_stop - c["start"],
                                "total": c["total"]})
                srv_ids.append(c["id"])
        out["events"] = events
        out["state"] = {"queue": [a for a, _ in queue],
                        "servers": srv_out,
                        "ids": {"queue": [i for _, i in queue], "servers": srv_ids}}
    return out
