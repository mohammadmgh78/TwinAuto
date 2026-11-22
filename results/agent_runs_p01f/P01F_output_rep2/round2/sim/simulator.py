"""Discrete-event simulator of the help desk (one FCFS queue, Server 1 + overflow Server 2).

Logic implemented as in the System description:
- Capacity 8 in system (waiting + in service); an arrival finding 8 balks.
- Server 1 starts the head of the queue whenever idle and the queue is non-empty
  (checked on a join and on a Server 1 completion).
- Server 2 starts the head of the queue only if idle and >= S2_THRESHOLD (3; stated 5) are
  waiting (counted after Server 1 has taken its customer); checked only when a
  customer joins the queue or when Server 2 completes a service.
- Same-instant order: departures, then arrivals (balk check, join), then starts
  (Server 1 first, then Server 2).
- At t_start the start phase is also run once for both servers, so that a state
  given "just before" a pending start at t_start is resolved (under the stated
  rules an idle server with a qualifying queue cannot persist, so this is only
  the completion of a start that is due at that instant).
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

CAPACITY = 8
# Round 2 change: the System description states 5. Validation round 1 shows Server 2
# is busier (y2 mean PIT 0.64-0.75) and time in system shorter (y1 mean PIT 0.23-0.30)
# than the model predicts, with the logic carrying ~0.9 of the importance. The only
# stated lever that makes Server 2 start more often is this threshold, so it is lowered.
S2_THRESHOLD = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_truncated_service(rng, mu, sigma, e):
    """Full requirement S ~ lognormal(mu, sigma) conditioned on S > e."""
    if e <= 0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    sf_e = norm.sf(z_e)
    if not sf_e > 0:
        return float(e)
    u = rng.uniform() * sf_e  # uniform on (0, sf_e)
    if u <= 0:
        u = np.nextafter(0.0, 1.0)
    s = float(math.exp(mu + sigma * norm.isf(u)))
    return max(s, float(e))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognorm_mu"])
    sigma = float(params["service_lognorm_sigma"])
    rate = float(params["arrival_rates"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_srv = fixed.get("service")
    srv_idx = 0

    def next_service():
        nonlocal srv_idx
        if fixed_srv is not None and srv_idx < len(fixed_srv):
            v = float(fixed_srv[srv_idx])
            srv_idx += 1
            return v
        return _draw_service(rng, mu, sigma)

    # ---- initial state -------------------------------------------------
    state = state or {}
    ids = state.get("ids") or {}
    q_arr = [float(a) for a in (state.get("queue") or [])]
    q_ids = list(ids.get("queue") or [-(i + 1) for i in range(len(q_arr))])
    srv_ids_in = list(ids.get("servers") or [-100, -101])
    servers_in = list(state.get("servers") or [None, None])
    while len(servers_in) < 2:
        servers_in.append(None)

    # each server: None or dict(arr, start, total, end, id)
    servers = [None, None]
    for k in range(2):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0) or 0.0)
        total = s.get("total")
        if total is None:
            total = _draw_truncated_service(rng, mu, sigma, e)
        total = float(total)
        cid = srv_ids_in[k] if k < len(srv_ids_in) and srv_ids_in[k] is not None else (-100 - k)
        st = t_start - e
        servers[k] = {"arr": float(s["arr"]), "start": st, "total": total,
                      "end": t_start + max(total - e, 0.0), "id": cid}

    queue = list(zip(q_arr, q_ids))  # FCFS list of (arr, id)

    # ---- arrival stream -----------------------------------------------
    if fixed_arr is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arr) if float(a) >= t_start]
        arr_pos = 0

        def peek_arrival():
            return arr_list[arr_pos][0] if arr_pos < len(arr_list) else math.inf

        def pop_arrival():
            nonlocal arr_pos
            a = arr_list[arr_pos]
            arr_pos += 1
            return a
    else:
        sim_next = [t_start + rng.exponential(1.0 / rate) if rate > 0 else math.inf]
        sim_id = [0]

        def peek_arrival():
            return sim_next[0]

        def pop_arrival():
            a = (sim_next[0], sim_id[0])
            sim_id[0] += 1
            sim_next[0] = a[0] + rng.exponential(1.0 / rate)
            return a

    # ---- bookkeeping ---------------------------------------------------
    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0

    def s2_overlap(st, end):
        return max(0.0, min(end, t_stop) - max(st, t_start))

    def n_in_system():
        return len(queue) + (servers[0] is not None) + (servers[1] is not None)

    def start(k, t):
        a, cid = queue.pop(0)
        total = next_service()
        servers[k] = {"arr": a, "start": t, "total": total, "end": t + total, "id": cid}
        if record:
            events.append((t, "start", cid, k + 1))

    def start_phase(t, check1, check2):
        if check1 and servers[0] is None and queue:
            start(0, t)
        if check2 and servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    first = True
    while True:
        t_dep = min((s["end"] for s in servers if s is not None), default=math.inf)
        t_arr = peek_arrival()
        t = min(t_dep, t_arr)
        if first and not (t == t_start and t < t_stop):
            # Resolve any start due at t_start before time advances.
            if t_start < t_stop:
                start_phase(t_start, True, True)
            first = False
            continue
        first = False
        if not (t < t_stop):
            break

        trig1 = trig2 = False
        # 1. departures
        for k in range(2):
            s = servers[k]
            if s is not None and s["end"] == t:
                sojourns.append(t - s["arr"])
                if k == 1:
                    s2_busy += s2_overlap(s["start"], t)
                    trig2 = True
                else:
                    trig1 = True
                if record:
                    events.append((t, "depart", s["id"], k + 1))
                servers[k] = None
        # 2. arrivals
        while peek_arrival() == t:
            a, cid = pop_arrival()
            if n_in_system() >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((t, "balk", cid, None))
            else:
                queue.append((a, cid))
                trig1 = trig2 = True
                if record:
                    events.append((t, "arrive", cid, None))
        # 3. starts (at t_start, run both checks once)
        if t == t_start:
            trig1 = trig2 = True
        start_phase(t, trig1, trig2)

    if servers[1] is not None:
        s2_busy += s2_overlap(servers[1]["start"], servers[1]["end"])

    width = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = float(s2_busy / width) if width > 0 else float("nan")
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
