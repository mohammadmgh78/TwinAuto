"""Discrete-event simulation of the help desk, one half-hour period at a time.

Logic (as in the System description of CLAUDE.md):
- one FCFS queue, two servers, capacity 8 in system (queue + in service);
  an arrival finding 8 in the system balks.
- Server 1 starts the head of the queue whenever it is idle and the queue is
  non-empty (checked at every event instant).
- Server 2 starts the head of the queue only if idle and >= s2_threshold (3;
  was 5 in round 1, 4 in round 2; changed after feedback rounds 1-2) customers are
  waiting (counted after Server 1 has taken its customer); checked only when
  Server 2 finishes a service or when a customer joins the queue.
- Order at the same instant: departures, arrivals (balk check, join),
  starts (Server 1 then Server 2).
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
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None

_NAN = float("nan")


def _trunc_lognormal_remaining(e, mu, sigma, rng):
    """Draw S ~ LogNormal(mu, sigma) conditioned on S > e; return S."""
    if e <= 0:
        return float(rng.lognormal(mu, sigma))
    z_e = (math.log(e) - mu) / sigma
    sf_e = float(ndtr(-z_e))  # P(S > e)
    if sf_e <= 0.0:
        return e
    u = 1.0 - rng.random()  # in (0, 1]
    # S = exp(mu + sigma * z) with P(Z > z) = u * sf_e
    z = -float(ndtri(u * sf_e))
    s = math.exp(mu + sigma * z)
    return max(s, e)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_lognormal"]["mu"])
    sigma = float(params["service_lognormal"]["sigma"])
    cap = int(params.get("capacity", 8))
    thr = int(params.get("s2_threshold", 3))
    rate = float(params["arrival_rates"][int(period)])

    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_srv = fixed.get("service")
    srv_idx = 0

    def next_service():
        nonlocal srv_idx
        if fixed_srv is not None and srv_idx < len(fixed_srv):
            s = float(fixed_srv[srv_idx])
            srv_idx += 1
            return s
        return float(rng.lognormal(mu, sigma))

    # ---- initial state -------------------------------------------------
    ids = state.get("ids") or {}
    q_times = [float(a) for a in state.get("queue", [])]
    q_ids = list(ids.get("queue") or [-(i + 1) for i in range(len(q_times))])
    srv_ids = list(ids.get("servers") or [-100, -101])

    # server record: dict(arr, start, total, dep, id) or None
    servers = [None, None]
    for k in range(2):
        s = state.get("servers", [None, None])[k]
        if s is None:
            continue
        e = float(s.get("elapsed", 0.0))
        tot = s.get("total")
        if tot is None:
            tot = _trunc_lognormal_remaining(e, mu, sigma, rng)
        tot = float(tot)
        rem = max(tot - e, 0.0)
        cid = srv_ids[k] if srv_ids[k] is not None else (-100 - k)
        servers[k] = {"arr": float(s["arr"]), "start": t_start - e,
                      "total": tot, "dep": t_start + rem, "id": cid}

    # ---- arrival stream ------------------------------------------------
    if fixed_arr is not None:
        arr_list = [(float(a), i) for i, a in enumerate(fixed_arr) if float(a) >= t_start]
        arr_pos = 0

        def peek_arrival():
            return arr_list[arr_pos] if arr_pos < len(arr_list) else None

        def pop_arrival():
            nonlocal arr_pos
            arr_pos += 1
    else:
        sim_next = [None]
        sim_count = [0]
        sim_last = [t_start]

        def _gen():
            if rate <= 0:
                sim_next[0] = (math.inf, -1)
                return
            t = sim_last[0] + float(rng.exponential(1.0 / rate))
            sim_next[0] = (t, sim_count[0])

        _gen()

        def peek_arrival():
            return sim_next[0] if sim_next[0][0] < math.inf else None

        def pop_arrival():
            sim_last[0] = sim_next[0][0]
            sim_count[0] += 1
            _gen()

    # ---- bookkeeping ---------------------------------------------------
    events = []
    n_balk = 0
    sojourns = []
    s2_busy = 0.0
    if servers[1] is not None:
        s2_busy_since = t_start
    else:
        s2_busy_since = None

    def start_service(k, t):
        nonlocal s2_busy_since
        a = q_times.pop(0)
        cid = q_ids.pop(0)
        tot = next_service()
        servers[k] = {"arr": a, "start": t, "total": tot, "dep": t + tot, "id": cid}
        if k == 1:
            s2_busy_since = t
        if record:
            events.append((t, "start", cid, k + 1))

    # ---- main loop -----------------------------------------------------
    while True:
        cand = []
        for k in range(2):
            if servers[k] is not None:
                cand.append(servers[k]["dep"])
        na = peek_arrival()
        if na is not None:
            cand.append(na[0])
        if not cand:
            break
        t = min(cand)
        if t >= t_stop:
            break

        s2_check = False
        # 1. departures
        for k in range(2):
            sv = servers[k]
            if sv is not None and sv["dep"] <= t:
                sojourns.append(t - sv["arr"])
                if record:
                    events.append((t, "depart", sv["id"], k + 1))
                servers[k] = None
                if k == 1:
                    s2_busy += t - s2_busy_since
                    s2_busy_since = None
                    s2_check = True
        # 2. arrivals at this instant
        while True:
            na = peek_arrival()
            if na is None or na[0] > t:
                break
            ta, cid = na
            pop_arrival()
            n_sys = len(q_times) + (servers[0] is not None) + (servers[1] is not None)
            if n_sys >= cap:
                n_balk += 1
                if record:
                    events.append((ta, "balk", cid, None))
            else:
                q_times.append(ta)
                q_ids.append(cid)
                s2_check = True
                if record:
                    events.append((ta, "arrive", cid, None))
        # 3. starts: Server 1, then Server 2
        if servers[0] is None and q_times:
            start_service(0, t)
        if s2_check and servers[1] is None and len(q_times) >= thr:
            start_service(1, t)

    if s2_busy_since is not None:
        s2_busy += t_stop - s2_busy_since
    width = t_stop - t_start
    y2 = s2_busy / width if width > 0 else _NAN
    y1 = float(np.mean(sojourns)) if sojourns else _NAN
    out = {"y": (y1, float(y2)), "n_balk": int(n_balk)}

    if record:
        out["events"] = events
        st_servers = []
        st_sids = []
        for k in range(2):
            sv = servers[k]
            if sv is None:
                st_servers.append(None)
                st_sids.append(None)
            else:
                st_servers.append({"arr": sv["arr"], "elapsed": t_stop - sv["start"],
                                   "total": sv["total"]})
                st_sids.append(sv["id"])
        out["state"] = {"queue": list(q_times), "servers": st_servers,
                        "ids": {"queue": list(q_ids), "servers": st_sids}}
    return out
