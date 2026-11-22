"""Discrete-event simulator of the help desk (one FCFS queue, Server 1 + overflow Server 2).

Logic implemented as stated in the System description of CLAUDE.md:
- capacity 8 in system (waiting + in service); an arrival finding 8 balks;
- Server 1 starts the head of the queue whenever it is idle and the queue is non-empty;
- Server 2 starts the head of the queue only if idle and >= S2_THRESHOLD (=3, stated: 5)
  are waiting (after Server 1
  has taken its customer), checked only at instants where Server 2 finished a service or
  a customer joined the queue;
- at one instant: departures first, then arrivals (balk check, join), then starts
  (Server 1, then Server 2).
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

CAPACITY = 8
# Round 2: lowered from the stated 5 to 4 waiting (equivalently: at least 5 customers in the
# system, counting Server 1's customer). Reason: round-1 feedback shows Server 2 is busier in
# reality (y2 mean PIT 0.65-0.71) and times in system shorter (y1 mean PIT 0.23-0.30), with the
# "Logic" importance share at ~0.9 for both outputs.
# Round 3: lowered further from 4 to 3. Round-2 feedback moved toward 0.5 but kept the same
# direction (y2 mean PIT 0.58-0.63, y1 mean PIT 0.27-0.36), Logic share still 0.83-0.84.
S2_THRESHOLD = 3
PERIOD_LEN = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- input models
def _draw_service(rng, params):
    ln = params["service_lognorm"]
    return float(math.exp(ln["mu"] + ln["sigma"] * rng.standard_normal()))


def _draw_remaining(rng, params, elapsed):
    """Remaining service of a customer in service for `elapsed` minutes, total unknown:
    S ~ lognormal conditioned on S > elapsed; return S - elapsed."""
    ln = params["service_lognorm"]
    mu, sigma = ln["mu"], ln["sigma"]
    if elapsed <= 0:
        return _draw_service(rng, params)
    a = (math.log(elapsed) - mu) / sigma
    tail = norm.sf(a)
    u = rng.random()
    if tail > 0:
        z = float(norm.isf(u * tail))
    else:
        z = a
    if not np.isfinite(z) or z < a:
        z = a
    s = math.exp(mu + sigma * z)
    return max(s - elapsed, 0.0)


# ---------------------------------------------------------------- simulator
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---- initial state
    ids = state.get("ids") if isinstance(state, dict) else None
    q_times = [float(a) for a in (state.get("queue") or [])]
    if ids and ids.get("queue") is not None:
        q_ids = list(ids["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_times))]
    queue = list(zip(q_ids, q_times))  # (id, arrival time)

    servers_in = list(state.get("servers") or [None, None])
    while len(servers_in) < 2:
        servers_in.append(None)
    if ids and ids.get("servers") is not None:
        s_ids = list(ids["servers"])
    else:
        s_ids = [-100, -101]

    # each busy server: dict(id, arr, start, total, dep)
    servers = [None, None]
    for k in range(2):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0) or 0.0)
        tot = s.get("total")
        if tot is None:
            rem = _draw_remaining(rng, params, e)
            tot = e + rem
        else:
            tot = float(tot)
            rem = max(tot - e, 0.0)
        cid = s_ids[k] if k < len(s_ids) and s_ids[k] is not None else (-100 - k)
        servers[k] = {"id": cid, "arr": float(s["arr"]), "start": t_start - e,
                      "total": tot, "dep": t_start + rem}

    # ---- arrivals
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arrivals = [(i, float(a)) for i, a in enumerate(fixed_arr)
                    if t_start <= float(a) < t_stop]
    else:
        rate = float(params["arrival_rates"][int(period)])
        arrivals = []
        if rate > 0:
            t = t_start
            i = 0
            while True:
                t += rng.exponential(1.0 / rate)
                if t >= t_stop:
                    break
                arrivals.append((i, t))
                i += 1
    arrivals.sort(key=lambda x: x[1])
    ai = 0

    fixed_srv = fixed.get("service")
    fixed_srv = list(fixed_srv) if fixed_srv is not None else []
    si = 0

    def next_service():
        nonlocal si
        if si < len(fixed_srv):
            v = float(fixed_srv[si])
            si += 1
            return v
        return _draw_service(rng, params)

    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0

    def start(k, t):
        cid, arr = queue.pop(0)
        tot = next_service()
        servers[k] = {"id": cid, "arr": arr, "start": t, "total": tot, "dep": t + tot}
        if record:
            events.append((t, "start", cid, k + 1))

    first = True
    while True:
        cand = []
        for k in range(2):
            if servers[k] is not None:
                cand.append(servers[k]["dep"])
        if ai < len(arrivals):
            cand.append(arrivals[ai][1])
        t = min(cand) if cand else math.inf
        if first:
            # S1 may need to start at t_start (e.g. a state with idle S1 and waiting customers)
            t = min(t, t_start)
        first = False
        if t >= t_stop:
            break

        s2_trigger = False
        joined = False
        # 1. departures
        for k in range(2):
            sv = servers[k]
            if sv is not None and sv["dep"] <= t:
                sojourns.append(t - sv["arr"])
                if k == 1:
                    s2_busy += max(0.0, t - max(sv["start"], t_start))
                    s2_trigger = True
                if record:
                    events.append((t, "depart", sv["id"], k + 1))
                servers[k] = None
        # 2. arrivals
        while ai < len(arrivals) and arrivals[ai][1] <= t:
            cid, at = arrivals[ai]
            ai += 1
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            else:
                queue.append((cid, at))
                joined = True
                if record:
                    events.append((t, "arrive", cid, None))
        if joined:
            s2_trigger = True
        # 3. starts
        if servers[0] is None and queue:
            start(0, t)
        if s2_trigger and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    # Server 2 busy time for customers still in service at t_stop
    if servers[1] is not None:
        s2_busy += max(0.0, t_stop - max(servers[1]["start"], t_start))

    width = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = float(s2_busy / width) if width > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_servers = []
        end_sids = []
        for k in range(2):
            sv = servers[k]
            if sv is None:
                end_servers.append(None)
                end_sids.append(None)
            else:
                end_servers.append({"arr": sv["arr"], "elapsed": t_stop - sv["start"],
                                    "total": sv["total"]})
                end_sids.append(sv["id"])
        out["events"] = events
        out["state"] = {
            "queue": [a for _, a in queue],
            "servers": end_servers,
            "ids": {"queue": [c for c, _ in queue], "servers": end_sids},
        }
    return out
