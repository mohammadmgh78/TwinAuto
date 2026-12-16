"""Discrete-event simulator of the help desk (see CLAUDE.md, *System description*).

Entry point: simulate_period(state, period, fixed, rng, params=None, t_start, t_stop, record)
"""

import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")

with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

CAPACITY = 8               # max customers in system (queue + service)
OVERFLOW_THRESHOLD = 3     # Server 2 starts only if at least this many are waiting
INF = float("inf")
NAN = float("nan")


def _draw_lognormal(rng, mu, sigma):
    """Unconditional draw of S with ln S ~ Normal(mu, sigma^2)."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_full_given_elapsed(rng, mu, sigma, e):
    """Full requirement S given S > e (elapsed e), per the System description.

    q = Phi((mu - ln e)/sigma);  S = exp(mu + sigma * Phi^{-1}(1 - V q)), V ~ U(0,1).
    If e == 0, S is drawn unconditionally.
    """
    if e <= 0:
        return _draw_lognormal(rng, mu, sigma)
    q = float(ndtr((mu - math.log(e)) / sigma))
    v = rng.uniform(0.0, 1.0)
    while v <= 0.0:
        v = rng.uniform(0.0, 1.0)
    return math.exp(mu + sigma * float(ndtri(1.0 - v * q)))


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_mu"])
    sigma = float(params["service_sigma"])
    lam = float(params["arrival_rates"][int(period)])

    fixed_arr = fixed.get("arrivals") if fixed else None
    fixed_svc = fixed.get("service") if fixed else None

    t_start = float(t_start)
    t_stop = float(t_stop)

    rec_events = [] if record else None

    def log(t, ev, cust, srv):
        if record:
            rec_events.append((t, ev, cust, srv))

    # ---- initial state -------------------------------------------------------
    q_times = list(state.get("queue", []))
    servers_in = list(state.get("servers", [None, None]))
    ids = state.get("ids")
    if ids is None:
        q_ids = [-(i + 1) for i in range(len(q_times))]
        s_ids = [-100, -101]
    else:
        q_ids = list(ids["queue"])
        s_ids = list(ids["servers"])

    queue = [{"arr": float(a), "id": i} for a, i in zip(q_times, q_ids)]

    servers = [None, None]        # each: dict(arr, id, start, end, total) or None
    busy2 = []                    # (start, end) of every Server 2 service, for y2
    for k in range(2):
        s = servers_in[k]
        if s is None:
            continue
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _draw_full_given_elapsed(rng, mu, sigma, e)
        total = float(total)
        start = t_start - e
        end = t_start + (total - e)   # departs at t_start if total - elapsed == 0
        servers[k] = {"arr": float(s["arr"]), "id": s_ids[k],
                      "start": start, "end": end, "total": total}
        if k == 1:
            busy2.append((start, end))

    # ---- arrivals ------------------------------------------------------------
    if fixed_arr is not None:
        pending = sorted(
            ((float(a), i) for i, a in enumerate(fixed_arr) if float(a) >= t_start),
            key=lambda x: (x[0], x[1]),
        )
        ptr = 0
        next_arr = pending[0][0] if pending else INF
        next_id = None
    else:
        pending = None
        ptr = 0
        next_arr = t_start + rng.exponential(1.0 / lam) if lam > 0 else INF
        next_id = 0

    # ---- service requirements ------------------------------------------------
    svc_ptr = 0

    def draw_service():
        nonlocal svc_ptr
        if fixed_svc is not None and svc_ptr < len(fixed_svc):
            s = float(fixed_svc[svc_ptr])
            svc_ptr += 1
            return s
        return _draw_lognormal(rng, mu, sigma)

    # ---- event loop ----------------------------------------------------------
    n_balk = 0
    sojourn_sum = 0.0
    n_dep = 0

    while True:
        t_dep = INF
        for s in servers:
            if s is not None and s["end"] < t_dep:
                t_dep = s["end"]
        t = t_dep if t_dep < next_arr else next_arr
        if t == INF or t >= t_stop:
            break

        # 1. departures at time t
        freed = [False, False]
        for k in range(2):
            s = servers[k]
            if s is not None and s["end"] == t:
                log(t, "depart", s["id"], k + 1)
                sojourn_sum += t - s["arr"]
                n_dep += 1
                servers[k] = None
                freed[k] = True

        # 2. arrival(s) at time t: balk or join (number in system after step 1)
        joined = False
        while next_arr == t:
            if pending is not None:
                cid = pending[ptr][1]
                ptr += 1
                next_arr = pending[ptr][0] if ptr < len(pending) else INF
            else:
                cid = next_id
                next_id += 1
                next_arr = t + rng.exponential(1.0 / lam) if lam > 0 else INF
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                log(t, "balk", cid, None)
            else:
                queue.append({"arr": t, "id": cid})
                log(t, "arrive", cid, None)
                joined = True

        # 3. Server 1 check (when Server 1 became free, or a customer joined)
        if freed[0] or joined:
            if servers[0] is None and queue:
                c = queue.pop(0)                       # head of queue
                S = draw_service()
                servers[0] = {"arr": c["arr"], "id": c["id"],
                              "start": t, "end": t + S, "total": S}
                log(t, "start", c["id"], 1)

        # 4. Server 2 check (when Server 2 became free, or a customer joined)
        if freed[1] or joined:
            if servers[1] is None and len(queue) >= OVERFLOW_THRESHOLD:
                c = queue.pop(0)                       # head of queue (longest waiting)
                S = draw_service()
                servers[1] = {"arr": c["arr"], "id": c["id"],
                              "start": t, "end": t + S, "total": S}
                busy2.append((t, t + S))
                log(t, "start", c["id"], 2)

    # ---- outputs over [t_start, t_stop) --------------------------------------
    y1 = sojourn_sum / n_dep if n_dep > 0 else NAN
    window = t_stop - t_start
    if window > 0:
        busy = 0.0
        for s_, e_ in busy2:
            busy += max(0.0, min(e_, t_stop) - max(s_, t_start))
        y2 = busy / window
    else:
        y2 = NAN

    out = {"y": (y1, y2), "n_balk": n_balk}

    if record:
        out["events"] = rec_events
        out["state"] = {
            "queue": [c["arr"] for c in queue],
            "servers": [
                None if s is None else
                {"arr": s["arr"], "elapsed": t_stop - s["start"], "total": s["total"]}
                for s in servers
            ],
            "ids": {
                "queue": [c["id"] for c in queue],
                "servers": [None if s is None else s["id"] for s in servers],
            },
        }
    return out
