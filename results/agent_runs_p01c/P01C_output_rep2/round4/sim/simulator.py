"""Discrete-event simulator of the two-server help desk (System description in CLAUDE.md).

Logic implemented:
- capacity 8 in system (waiting + in service); an arrival that finds 8 balks.
- one FCFS queue; admitted customer joins the back of the queue.
- Server 1: starts the front customer whenever idle and queue non-empty
  (checked after an admission and after a Server 1 departure).
- Server 2 (overflow): starts the front customer only if idle and >= 3 waiting,
  checked only (1) after an admission (after Server 1's rule) and
  (2) right after a Server 2 departure. One customer per check.
- Same instant: departures before arrivals; Server 1 departure before Server 2's.
- Service requirement drawn when a customer starts service, in start order.
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
S2_THRESHOLD = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except FileNotFoundError:  # pragma: no cover
    _DEFAULT_PARAMS = None


def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_conditional_service(rng, mu, sigma, e):
    """Draw total S ~ LogNormal(mu, sigma) conditional on S > e (inverse CDF)."""
    if e is None or e <= 0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    q = float(ndtr(-z_e))  # P(Z > z_e)
    v = rng.random()
    if q > 1e-300:
        p = v * q  # upper-tail probability of the draw, in (0, q]
        if p <= 0.0:
            p = 1e-320
        z = -float(ndtri(p))
        if not math.isfinite(z) or z < z_e:
            z = z_e
    else:
        # extreme tail: Z | Z > z_e  ~  z_e + Exp(1)/z_e (Mills-ratio approximation)
        z = z_e - math.log(1.0 - v) / z_e
    s = math.exp(mu + sigma * z)
    return max(s, e)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service"]["mu"])
    sigma = float(params["service"]["sigma"])
    rate = float(params["arrival_rates"][int(period)])
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_srv = fixed.get("service")
    srv_list = list(fixed_srv) if fixed_srv is not None else []
    srv_idx = 0

    # ---------------- initial state ----------------
    state = state or {}
    q_times = list(state.get("queue") or [])
    servers_in = list(state.get("servers") or [None, None])
    while len(servers_in) < 2:
        servers_in.append(None)
    ids = state.get("ids")
    if ids is not None:
        q_ids = list(ids.get("queue") or [])
        s_ids = list(ids.get("servers") or [None, None])
    else:
        q_ids = [-(i + 1) for i in range(len(q_times))]
        s_ids = [-100 if servers_in[0] is not None else None,
                 -101 if servers_in[1] is not None else None]
    if len(q_ids) < len(q_times):  # pad defensively
        q_ids += [-(i + 1) for i in range(len(q_ids), len(q_times))]
    while len(s_ids) < 2:
        s_ids.append(None)

    queue = [(float(a), cid) for a, cid in zip(q_times, q_ids)]  # FCFS, front at 0

    # server record: dict(arr, cid, start, total, dep) or None
    srv = [None, None]
    for k in range(2):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s.get("elapsed") or 0.0)
        tot = s.get("total")
        if tot is None:
            tot = _draw_conditional_service(rng, mu, sigma, e)
        tot = float(tot)
        rem = max(tot - e, 0.0)
        cid = s_ids[k]
        if cid is None:
            cid = -100 - k
        srv[k] = {"arr": float(s["arr"]), "cid": cid, "start": t_start - e,
                  "total": tot, "dep": t_start + rem}

    # ---------------- arrivals ----------------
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

    # ---------------- bookkeeping ----------------
    events = []
    sojourns = []
    n_balk = 0
    s2_busy = 0.0
    s2_busy_from = t_start if srv[1] is not None else None

    def next_service():
        nonlocal srv_idx
        if srv_idx < len(srv_list):
            v = float(srv_list[srv_idx])
            srv_idx += 1
            return v
        return _draw_service(rng, mu, sigma)

    def start(k, t):
        nonlocal s2_busy_from
        a, cid = queue.pop(0)
        tot = next_service()
        srv[k] = {"arr": a, "cid": cid, "start": t, "total": tot, "dep": t + tot}
        if k == 1:
            s2_busy_from = t
        if record:
            events.append((t, "start", cid, k + 1))

    def depart(k, t):
        nonlocal s2_busy, s2_busy_from
        c = srv[k]
        if record:
            events.append((t, "depart", c["cid"], k + 1))
        sojourns.append(t - c["arr"])
        srv[k] = None
        if k == 1:
            s2_busy += t - s2_busy_from
            s2_busy_from = None
            if len(queue) >= S2_THRESHOLD:       # Server 2 rule, moment type 2
                start(1, t)
        else:
            if queue:                            # Server 1 rule
                start(0, t)

    def arrive(t, cid):
        nonlocal n_balk
        n_sys = len(queue) + (srv[0] is not None) + (srv[1] is not None)
        if n_sys >= CAPACITY:
            n_balk += 1
            if record:
                events.append((t, "balk", cid, None))
            return
        if record:
            events.append((t, "arrive", cid, None))
        queue.append((t, cid))
        if srv[0] is None and queue:             # Server 1 rule
            start(0, t)
        if srv[1] is None and len(queue) >= S2_THRESHOLD:  # Server 2 rule, type 1
            start(1, t)

    # ---------------- main loop ----------------
    INF = math.inf
    while True:
        d1 = srv[0]["dep"] if srv[0] is not None else INF
        d2 = srv[1]["dep"] if srv[1] is not None else INF
        ta = arrivals[a_idx][0] if a_idx < len(arrivals) else INF
        td = min(d1, d2)
        if td <= ta:
            if td >= t_stop:
                break
            if d1 <= d2:
                depart(0, d1)
            else:
                depart(1, d2)
        else:
            if ta >= t_stop:
                break
            t, cid = arrivals[a_idx]
            a_idx += 1
            arrive(t, cid)

    # ---------------- outputs ----------------
    if srv[1] is not None and s2_busy_from is not None:
        s2_busy += t_stop - max(s2_busy_from, t_start)
    win = t_stop - t_start
    y1 = float(np.mean(sojourns)) if sojourns else float("nan")
    y2 = s2_busy / win if win > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_servers = []
        end_sids = []
        for k in range(2):
            c = srv[k]
            if c is None:
                end_servers.append(None)
                end_sids.append(None)
            else:
                end_servers.append({"arr": c["arr"], "elapsed": t_stop - c["start"],
                                    "total": c["total"]})
                end_sids.append(c["cid"])
        out["events"] = events
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [cid for _, cid in queue], "servers": end_sids},
        }
    return out
