"""Discrete-event simulator of the call centre (Premium / Standard customers, 3 agents).

Implements the System description (Logic, Input models, Interface) as written.
Only the parameters fitted by sim/fit.py are used; no data files are read at call time.
"""

import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri  # standard normal cdf / inverse cdf

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")

try:
    with open(_PARAMS_PATH, "r", encoding="utf-8") as _fh:
        _DEFAULT_PARAMS = json.load(_fh)
except FileNotFoundError:  # params must then be passed explicitly
    _DEFAULT_PARAMS = None

N_AGENTS = 3
WAIT_THRESHOLD = 5.0       # rule 1 threshold (minutes)
NS_WEIGHT = 0.5            # rule 1: w + NS_WEIGHT * nS >= WAIT_THRESHOLD


def _get_params(params):
    if params is None:
        if _DEFAULT_PARAMS is None:
            raise RuntimeError("sim/params.json not found; run sim/fit.py first")
        return _DEFAULT_PARAMS
    return params


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    params = _get_params(params)
    fixed = fixed or {}
    fx_arr = {"P": fixed.get("arrivals_premium"), "S": fixed.get("arrivals_standard")}
    fx_svc = fixed.get("service")
    t_start = float(t_start)
    t_stop = float(t_stop)
    period = int(period)
    if not (0 <= period < len(params["arrival_rate"]["P"])):
        raise ValueError(f"period out of range: {period}")

    mu = float(params["service_mu"])
    sigma = float(params["service_sigma"])

    # ------------------------------------------------------------------ arrivals
    arrivals = _build_arrivals(rng, params, period, fx_arr, t_start, t_stop)
    # arrivals: list of (time, cls, id) sorted by (time, P before S, order)

    # ------------------------------------------------------------------ state
    queue = []
    q_in = list(state.get("queue") or [])
    ids = state.get("ids")
    if ids is not None and ids.get("queue") is not None:
        q_ids = list(ids["queue"])
    else:
        q_ids = [-(i + 1) for i in range(len(q_in))]
    for i, c in enumerate(q_in):
        queue.append({"id": q_ids[i], "arr": float(c["arr"]), "cls": c["cls"]})

    servers = [None] * N_AGENTS
    s_in = list(state.get("servers") or [None] * N_AGENTS)
    if len(s_in) != N_AGENTS:
        raise ValueError("state['servers'] must have 3 entries")
    if ids is not None and ids.get("servers") is not None:
        s_ids = list(ids["servers"])
    else:
        s_ids = [-100 - k for k in range(N_AGENTS)]

    svc_fixed = list(fx_svc) if fx_svc is not None else []
    svc_pos = [0]  # index into svc_fixed (mutable for closure)

    def draw_service():
        """Requirement for a customer starting service: fixed list first, then unconditional lognormal."""
        if svc_pos[0] < len(svc_fixed):
            v = float(svc_fixed[svc_pos[0]])
            svc_pos[0] += 1
            return v
        return float(np.exp(mu + sigma * rng.standard_normal()))

    def draw_total_given_elapsed(e):
        """Total requirement drawn from the lognormal conditioned on exceeding e:
        U ~ Uniform(F(e), 1), total = F^{-1}(U)."""
        if e <= 0.0:
            return float(np.exp(mu + sigma * rng.standard_normal()))
        f_e = float(ndtr((np.log(e) - mu) / sigma))
        if f_e >= 1.0:
            # numerically impossible tail (F(e) rounds to 1): the requirement is e
            return e
        u = f_e + (1.0 - f_e) * rng.random()
        u = min(u, np.nextafter(1.0, 0.0))
        return float(np.exp(mu + sigma * ndtri(u)))

    for k in range(N_AGENTS):
        s = s_in[k]
        if s is None:
            continue
        e = float(s["elapsed"])
        if s.get("total") is not None:
            total = float(s["total"])
            remaining = total - e
        else:
            total = draw_total_given_elapsed(e)
            remaining = total - e
        if remaining < 0:
            raise ValueError(f"agent {k + 1}: elapsed exceeds total service")
        servers[k] = {
            "id": s_ids[k],
            "arr": float(s["arr"]),
            "cls": s["cls"],
            "svc_start": t_start - e,     # so that elapsed(t) = t - svc_start
            "dep": t_start + remaining,   # absolute departure time
            "total": total,
        }

    events = []
    starts = []  # (cls, wait) for every start processed in the window

    # ------------------------------------------------------------------ logic
    def select(t):
        """Selection rule at time t; returns index into queue (queue non-empty).

        W = longest-waiting Standard (earliest arrival); w = t - arr(W); nS = waiting Standard count.
        1. W exists and w + 0.5 * nS >= 5 -> W
        2. else a Premium is waiting -> longest-waiting Premium (earliest arrival)
        3. else W
        """
        s_idx = None
        n_s = 0
        p_idx = None
        for i, c in enumerate(queue):
            if c["cls"] == "S":
                n_s += 1
                if s_idx is None or (c["arr"], i) < (queue[s_idx]["arr"], s_idx):
                    s_idx = i
            else:
                if p_idx is None or (c["arr"], i) < (queue[p_idx]["arr"], p_idx):
                    p_idx = i                              # earliest-arriving Premium
        if s_idx is not None and (t - queue[s_idx]["arr"]) + NS_WEIGHT * n_s >= WAIT_THRESHOLD:
            return s_idx                                   # rule 1
        if p_idx is not None:
            return p_idx                                   # rule 2
        return s_idx                                       # rule 3

    def start(k, cust, t):
        req = draw_service()
        servers[k] = {
            "id": cust["id"],
            "arr": cust["arr"],
            "cls": cust["cls"],
            "svc_start": t,
            "dep": t + req,
            "total": req,
        }
        starts.append((cust["cls"], t - cust["arr"]))
        if record:
            events.append((t, "start", cust["id"], k + 1, cust["cls"]))

    def depart(k, t):
        s = servers[k]
        if record:
            events.append((t, "depart", s["id"], k + 1, s["cls"]))
        servers[k] = None
        if queue:
            i = select(t)
            cust = queue.pop(i)
            start(k, cust, t)

    def arrive(cust, t):
        if record:
            events.append((t, "arrive", cust["id"], None, cust["cls"]))
        for k in range(N_AGENTS):
            if servers[k] is None:
                start(k, cust, t)
                return
        queue.append(cust)

    # Starting state: idle agents (lowest-numbered first) take customers while queue is non-empty.
    if t_start < t_stop:
        while queue:
            idle = next((k for k in range(N_AGENTS) if servers[k] is None), None)
            if idle is None:
                break
            i = select(t_start)
            cust = queue.pop(i)
            start(idle, cust, t_start)

    # Event loop over [t_start, t_stop).
    ptr = 0
    n_arr = len(arrivals)
    while True:
        t_dep = min((s["dep"] for s in servers if s is not None), default=math.inf)
        t_arr = arrivals[ptr][0] if ptr < n_arr else math.inf
        t = min(t_dep, t_arr)
        if t == math.inf or t >= t_stop:
            break
        # Process every event at time t: departures (agent order) first, then arrivals.
        while True:
            k = next((k for k in range(N_AGENTS)
                      if servers[k] is not None and servers[k]["dep"] == t), None)
            if k is not None:
                depart(k, t)
                continue
            if ptr < n_arr and arrivals[ptr][0] == t:
                _, cls, cid = arrivals[ptr]
                ptr += 1
                arrive({"id": cid, "arr": t, "cls": cls}, t)
                continue
            break

    # ------------------------------------------------------------------ outputs
    w_p = [w for c, w in starts if c == "P"]
    w_s = [w for c, w in starts if c == "S"]
    y1 = float(np.mean(w_p)) if w_p else float("nan")
    y2 = float(np.mean(w_s)) if w_s else float("nan")
    out = {"y": (y1, y2)}

    if record:
        end_queue = [{"arr": c["arr"], "cls": c["cls"]} for c in queue]
        end_servers = []
        for s in servers:
            if s is None:
                end_servers.append(None)
            else:
                end_servers.append({
                    "arr": s["arr"],
                    "cls": s["cls"],
                    "elapsed": t_stop - s["svc_start"],
                    "total": s["total"],
                })
        out["events"] = events
        out["state"] = {
            "queue": end_queue,
            "servers": end_servers,
            "ids": {
                "queue": [c["id"] for c in queue],
                "servers": [None if s is None else s["id"] for s in servers],
            },
        }
    return out


def _build_arrivals(rng, params, period, fx_arr, t_start, t_stop):
    """Return sorted list of (time, cls, id) for arrivals in [t_start, t_stop).

    - If both types are fixed, ids are the positions among all arrivals of the period.
    - Otherwise ids are 0, 1, 2, ... in time order from t_start.
    """
    rates = params["arrival_rate"]
    both_fixed = fx_arr["P"] is not None and fx_arr["S"] is not None

    if both_fixed:
        items = []
        for cls in ("P", "S"):
            for j, t in enumerate(fx_arr[cls]):
                items.append((float(t), 0 if cls == "P" else 1, j, cls))
        items.sort(key=lambda x: (x[0], x[1], x[2]))
        out = []
        for pos, (t, _, _, cls) in enumerate(items):
            if t_start <= t < t_stop:
                out.append((t, cls, pos))
        return out

    merged = []
    for cls in ("P", "S"):
        if fx_arr[cls] is not None:
            times = [float(t) for t in fx_arr[cls] if t_start <= float(t) < t_stop]
        else:
            rate = float(rates[cls][period])
            times = []
            if rate > 0:
                t = t_start
                while True:
                    t += float(rng.exponential(scale=1.0 / rate))
                    if t >= t_stop:
                        break
                    times.append(t)
        merged.extend((t, 0 if cls == "P" else 1, j, cls) for j, t in enumerate(times))
    merged.sort(key=lambda x: (x[0], x[1], x[2]))
    return [(t, cls, i) for i, (t, _, _, cls) in enumerate(merged)]
