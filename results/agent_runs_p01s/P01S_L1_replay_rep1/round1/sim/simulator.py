"""Discrete-event simulator of the two-server help desk (see CLAUDE.md, System description)."""

import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri

MAX_IN_SYSTEM = 8      # balk when the number in the system is already 8
OVERFLOW_THRESHOLD = 5  # Server 2 starts only if at least 5 customers are waiting

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _remaining_total(e, mu, sigma, rng):
    """Draw the full requirement of a customer already served for e minutes.

    Lognormal conditioned on exceeding e: U = F(e) + (1 - F(e)) V, total = exp(mu + sigma * Phi^-1(U)).
    """
    V = rng.random()
    Fe = float(ndtr((math.log(e) - mu) / sigma)) if e > 0 else 0.0
    U = Fe + (1.0 - Fe) * V
    if U >= 1.0:
        return float(e)
    total = math.exp(mu + sigma * float(ndtri(U))) if U > 0 else 0.0
    return max(total, float(e))  # guard against rounding; total - e is never negative


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["service_mu"])
    sigma = float(p["service_sigma"])
    lam = float(p["arrival_rate"][int(period)])

    t0 = float(t_start)
    t1 = float(t_stop)
    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_svc = fixed.get("service")
    svc_list = None if fixed_svc is None else [float(x) for x in fixed_svc]
    svc_pos = 0

    events = [] if record else None

    def rec(t, ev, cust, srv):
        if record:
            events.append((float(t), ev, cust, srv))

    def draw_service():
        nonlocal svc_pos
        if svc_list is not None and svc_pos < len(svc_list):
            v = svc_list[svc_pos]
            svc_pos += 1
            return v
        return float(math.exp(mu + sigma * rng.standard_normal()))

    # ---- input state -------------------------------------------------------
    ids_in = state.get("ids") or {}
    q_arr = [float(a) for a in state.get("queue", [])]
    if ids_in.get("queue") is not None:
        q_ids = list(ids_in["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_arr))]
    if ids_in.get("servers") is not None:
        s_ids = list(ids_in["servers"])
    else:
        s_ids = [-100, -101]

    queue = deque(zip(q_arr, q_ids))
    servers = [None, None]  # each: {'arr', 'id', 'start', 'total', 'depart'}
    y2_acc = 0.0            # Server 2 busy time inside [t0, t1)
    dep_sum = 0.0
    dep_n = 0
    n_balk = 0

    for k in (0, 1):
        s = state["servers"][k]
        if s is None:
            continue
        e = float(s["elapsed"])
        tot = s.get("total")
        tot = _remaining_total(e, mu, sigma, rng) if tot is None else float(tot)
        dep = t0 + max(0.0, tot - e)
        servers[k] = {
            "arr": float(s["arr"]),
            "id": s_ids[k],
            "start": t0 - e,
            "total": tot,
            "depart": dep,
        }
        if k == 1:
            y2_acc += max(0.0, min(dep, t1) - t0)

    # ---- start rules -------------------------------------------------------
    def start(k, t):
        nonlocal y2_acc
        arr, cid = queue.popleft()
        T = draw_service()
        dep = t + T
        servers[k] = {"arr": arr, "id": cid, "start": t, "total": T, "depart": dep}
        rec(t, "start", cid, k + 1)
        if k == 1:
            y2_acc += max(0.0, min(dep, t1) - t)

    def start_checks(t):
        # Server 1 rule first, then Server 2 rule; each starts at most one customer.
        if servers[0] is None and len(queue) >= 1:
            start(0, t)
        if servers[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
            start(1, t)

    # Start checks made once before the first event at t_start.
    if t0 < t1:
        start_checks(t0)

    # ---- arrivals ----------------------------------------------------------
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if t0 <= float(a) < t1]
        arrivals.sort(key=lambda x: (x[0], x[1]))
    else:
        arrivals = []
        if lam > 0:
            t = t0
            i = 0
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t1:
                    break
                arrivals.append((t, i))
                i += 1

    # ---- event loop --------------------------------------------------------
    ai = 0
    while True:
        # earliest departure; Server 1 wins ties
        nd = None
        ks = None
        for k in (0, 1):
            s = servers[k]
            if s is not None and (nd is None or s["depart"] < nd):
                nd = s["depart"]
                ks = k
        na = arrivals[ai][0] if ai < len(arrivals) else None

        if nd is None and na is None:
            break
        if nd is not None and (na is None or nd <= na):
            next_t, kind = nd, "dep"
        else:
            next_t, kind = na, "arr"
        if next_t >= t1:
            break

        if kind == "dep":
            s = servers[ks]
            servers[ks] = None
            rec(next_t, "depart", s["id"], ks + 1)
            dep_sum += next_t - s["arr"]
            dep_n += 1
            start_checks(next_t)
        else:
            a_t, cid = arrivals[ai]
            ai += 1
            in_system = len(queue) + sum(1 for s in servers if s is not None)
            if in_system >= MAX_IN_SYSTEM:
                rec(a_t, "balk", cid, None)
                n_balk += 1
            else:
                rec(a_t, "arrive", cid, None)
                queue.append((a_t, cid))
                start_checks(a_t)

    # ---- outputs -----------------------------------------------------------
    span = t1 - t0
    y1 = dep_sum / dep_n if dep_n > 0 else float("nan")
    y2 = y2_acc / span if span > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        srv_state = []
        srv_ids = []
        for s in servers:
            if s is None:
                srv_state.append(None)
                srv_ids.append(None)
            else:
                srv_state.append({
                    "arr": s["arr"],
                    "elapsed": t1 - s["start"],
                    "total": s["total"],
                })
                srv_ids.append(s["id"])
        out["events"] = events
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": srv_state,
            "ids": {"queue": [c for _, c in queue], "servers": srv_ids},
        }
    return out
