"""Discrete-event simulator of the help desk (two servers, one FCFS queue).

Built from the System description in CLAUDE.md. Logic and input models are
implemented exactly as written there.

Random draws, in order, for one call:
  1. If arrivals are not fixed: successive exponential gaps from t_start
     (rate = arrival_rate_per_min[period]) until t >= t_stop.
  2. For each server in the given state whose total is None, in order S1 then S2:
     - elapsed e > 0: one uniform U, total = exp(mu + sigma * Phi^-1(F(e) + (1-F(e)) U))
     - elapsed e = 0: one standard normal Z, total = exp(mu + sigma * Z)
  3. Each service start with no fixed requirement left: one standard normal Z,
     requirement = exp(mu + sigma * Z).
"""

import json
import math
import os
from collections import deque

import numpy as np
from scipy.special import ndtr, ndtri


_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")


def _load_default_params():
    try:
        with open(_PARAMS_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return None


_DEFAULT_PARAMS = _load_default_params()

_N_PERIODS = 16
_CAPACITY = 8          # max customers in the system
_S2_THRESHOLD = 5      # Server 2 starts only if at least this many are waiting
_U_CLIP = 1e-16


def _resolve_params(params):
    if params is None:
        if _DEFAULT_PARAMS is None:
            raise RuntimeError("sim/params.json not found; run sim/fit.py first")
        return _DEFAULT_PARAMS
    return params


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _resolve_params(params)
    if not 0 <= int(period) < _N_PERIODS:
        raise ValueError(f"period out of range: {period}")
    lam = float(p["arrival_rate_per_min"][int(period)])
    mu = float(p["service_mu"])
    sigma = float(p["service_sigma"])

    if fixed is None:
        fixed = {}
    fixed_arr = fixed.get("arrivals")
    fixed_svc = fixed.get("service")
    svc_idx = 0  # index into fixed_svc for starts at or after t_start

    t_start = float(t_start)
    t_stop = float(t_stop)

    # ---- customer ids of the given state -------------------------------
    q_in = [float(a) for a in state.get("queue", [])]
    srv_in = list(state.get("servers", [None, None]))
    ids_in = state.get("ids")
    if ids_in is None:
        q_ids = [-(k + 1) for k in range(len(q_in))]
        s_ids = [-100, -101]
    else:
        q_ids = list(ids_in.get("queue", [-(k + 1) for k in range(len(q_in))]))
        s_ids = list(ids_in.get("servers", [-100, -101]))
    if len(q_ids) != len(q_in):
        raise ValueError("ids['queue'] does not match state['queue']")

    # ---- arrivals in the window: list of (time, id), processed in order ----
    if fixed_arr is not None:
        arr_all = [(float(t), i) for i, t in enumerate(fixed_arr)
                   if t_start <= float(t) < t_stop]
        arr_all.sort(key=lambda x: (x[0], x[1]))
    else:
        arr_all = []
        if lam > 0:
            t = t_start
            k = 0
            while True:
                t = t + rng.exponential(1.0 / lam)
                if t >= t_stop:
                    break
                arr_all.append((t, k))
                k += 1
    n_arr = len(arr_all)
    ai = 0

    # ---- initial servers --------------------------------------------------
    def draw_total_given_elapsed(e):
        if e > 0.0:
            F = float(ndtr((math.log(e) - mu) / sigma))
            U = rng.random()
            u = F + (1.0 - F) * U
            u = min(max(u, _U_CLIP), 1.0 - _U_CLIP)
            return math.exp(mu + sigma * float(ndtri(u)))
        z = rng.standard_normal()
        return math.exp(mu + sigma * z)

    def draw_requirement():
        nonlocal svc_idx
        if fixed_svc is not None and svc_idx < len(fixed_svc):
            v = float(fixed_svc[svc_idx])
            svc_idx += 1
            return v
        return math.exp(mu + sigma * rng.standard_normal())

    srv = [None, None]  # each: dict(arr, id, total, start, dep)
    s2_intervals = []   # (start, dep) for every service on Server 2
    for i in range(2):
        s = srv_in[i]
        if s is None:
            continue
        e = float(s["elapsed"])
        total = s.get("total")
        srv[i] = {"arr": float(s["arr"]), "id": s_ids[i],
                  "total": None if total is None else float(total),
                  "start": t_start - e, "elapsed0": e}

    # draw totals for in-service customers whose total is not given (S1 then S2)
    for i in range(2):
        if srv[i] is not None and srv[i]["total"] is None:
            srv[i]["total"] = draw_total_given_elapsed(srv[i]["elapsed0"])
    for i in range(2):
        if srv[i] is not None:
            total = float(srv[i]["total"])
            srv[i]["total"] = total
            e = srv[i]["elapsed0"]
            srv[i]["dep"] = t_start + max(total - e, 0.0)
            if i == 1:
                s2_intervals.append((srv[i]["start"], srv[i]["dep"]))

    queue = deque((float(a), q_ids[k]) for k, a in enumerate(q_in))

    events = [] if record else None
    n_balk = 0
    y1_sum = 0.0
    y1_cnt = 0

    def rec(time, ev, cust, server):
        if events is not None:
            events.append((time, ev, cust, server))

    def start_service(i, arr, cid, t):
        total = draw_requirement()
        dep = t + total
        srv[i] = {"arr": arr, "id": cid, "total": total, "start": t, "dep": dep}
        if i == 1:
            s2_intervals.append((t, dep))
        rec(t, "start", cid, i + 1)

    def dispatch(t, check_s2):
        # Server 1 rule
        if srv[0] is None and queue:
            arr, cid = queue.popleft()
            start_service(0, arr, cid, t)
        # Server 2 rule (only at its check moments)
        if check_s2 and srv[1] is None and len(queue) >= _S2_THRESHOLD:
            arr, cid = queue.popleft()
            start_service(1, arr, cid, t)

    def busy_count():
        return (srv[0] is not None) + (srv[1] is not None)

    # ---- event loop -------------------------------------------------------
    while True:
        t_dep = math.inf
        for i in range(2):
            if srv[i] is not None and srv[i]["dep"] < t_stop and srv[i]["dep"] < t_dep:
                t_dep = srv[i]["dep"]
        t_arr = arr_all[ai][0] if ai < n_arr else math.inf
        if math.isinf(t_dep) and math.isinf(t_arr):
            break

        if t_dep <= t_arr:
            # all departures at instant t_dep: Server 1 first, dispatch after each
            t = t_dep
            while True:
                if srv[0] is not None and srv[0]["dep"] == t:
                    s = srv[0]
                    srv[0] = None
                    rec(t, "depart", s["id"], 1)
                    y1_sum += t - s["arr"]
                    y1_cnt += 1
                    dispatch(t, check_s2=False)
                elif srv[1] is not None and srv[1]["dep"] == t:
                    s = srv[1]
                    srv[1] = None
                    rec(t, "depart", s["id"], 2)
                    y1_sum += t - s["arr"]
                    y1_cnt += 1
                    dispatch(t, check_s2=True)
                else:
                    break
        else:
            t, cid = arr_all[ai]
            ai += 1
            if len(queue) + busy_count() >= _CAPACITY:
                n_balk += 1
                rec(t, "balk", cid, None)
                # "after each event" the Server 1 rule applies; the Server 2
                # check is made only at its two moments, so it is not made here
                dispatch(t, check_s2=False)
            else:
                rec(t, "arrive", cid, None)
                queue.append((t, cid))
                dispatch(t, check_s2=True)

    # ---- outputs ----------------------------------------------------------
    y1 = (y1_sum / y1_cnt) if y1_cnt > 0 else float("nan")
    window = t_stop - t_start
    if window > 0:
        busy2 = 0.0
        for (st, dp) in s2_intervals:
            lo = max(st, t_start)
            hi = min(dp, t_stop)
            if hi > lo:
                busy2 += hi - lo
        y2 = busy2 / window
    else:
        y2 = float("nan")

    result = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        end_servers = []
        end_ids = []
        for i in range(2):
            s = srv[i]
            if s is None:
                end_servers.append(None)
                end_ids.append(None)
            else:
                if s["dep"] == t_stop:
                    elapsed = s["total"]
                else:
                    elapsed = t_stop - s["start"]
                end_servers.append({"arr": s["arr"], "elapsed": float(elapsed),
                                    "total": float(s["total"])})
                end_ids.append(s["id"])
        result["events"] = events
        result["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [c for _, c in queue], "servers": end_ids},
        }
    return result
