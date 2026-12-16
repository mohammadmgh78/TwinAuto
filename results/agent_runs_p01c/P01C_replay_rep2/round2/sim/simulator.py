"""Discrete-event simulator of the two-agent help desk (System description in CLAUDE.md).

Logic implemented:
- Capacity 8 in system (waiting + in service). An arrival that finds 8 balks
  ('balk' event only); otherwise 'arrive' and joins the end of the single FCFS line.
- Server 1 rule: idle and line non-empty -> start front customer.
  Checked when a customer joins the line and when Server 1 becomes free.
- Server 2 rule: idle and >= 3 waiting (after Server 1's rule) -> start front customer.
  Checked when Server 2 becomes free and when a customer joins the line,
  always after Server 1's rule.
- Non-preemptive service; same service distribution for both servers.
- Same-instant ordering: departures first (Server 1 before Server 2), each followed by
  the start-rule checks; then arrivals in order of time, each followed by the admission
  decision and the start-rule checks.
- The state passed in is the state just before any event at t_start; the start rules
  (Server 1, then Server 2) are applied once at t_start before processing events, so a
  pending start at t_start (e.g. a state taken between a departure and the start it
  triggers) is carried out.
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

CAPACITY = 8
S2_THRESHOLD = 3

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
try:
    with open(_PARAMS_PATH, "r", encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
except OSError:
    _DEFAULT_PARAMS = None


# ---------------------------------------------------------------- service draws
def _draw_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _draw_conditional_service(rng, mu, sigma, e):
    """Draw S ~ lognormal(mu, sigma) restricted to S > e (inverse CDF on the upper tail)."""
    if e is None or e <= 0.0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    sf_e = float(ndtr(-z_e))  # P(S > e)
    if sf_e <= 0.0:
        return float(e)
    # V uniform on (0, sf_e); S = F^-1(1 - V) = exp(mu - sigma * ndtri(V))
    v = rng.uniform(0.0, sf_e)
    while v <= 0.0:
        v = rng.uniform(0.0, sf_e)
    s = math.exp(mu - sigma * float(ndtri(v)))
    return max(s, float(e))


# ---------------------------------------------------------------- main function
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("No params given and sim/params.json could not be loaded")
    mu = float(params["service"]["mu"])
    sigma = float(params["service"]["sigma"])
    rate = float(params["arrival"]["rates_per_min"][int(period)])

    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    state = state or {"queue": [], "servers": [None, None]}

    # ---------------- initial state
    ids = state.get("ids") or {}
    q_times = [float(a) for a in (state.get("queue") or [])]
    q_ids = ids.get("queue")
    if q_ids is None or len(q_ids) != len(q_times):
        q_ids = [-(i + 1) for i in range(len(q_times))]
    queue = [[a, cid] for a, cid in zip(q_times, q_ids)]  # front first

    srv_in = list(state.get("servers") or [None, None])
    while len(srv_in) < 2:
        srv_in.append(None)
    s_ids = ids.get("servers")
    if s_ids is None or len(s_ids) != 2:
        s_ids = [-100, -101]
    default_sids = [-100, -101]

    # server record: dict(arr, id, start, total, dep) or None
    servers = [None, None]
    for k in range(2):
        s = srv_in[k]
        if s is None:
            continue
        elapsed = float(s.get("elapsed") or 0.0)
        total = s.get("total")
        if total is None:
            total = _draw_conditional_service(rng, mu, sigma, elapsed)
        total = float(total)
        remaining = max(total - elapsed, 0.0)
        cid = s_ids[k] if s_ids[k] is not None else default_sids[k]
        servers[k] = {"arr": float(s["arr"]), "id": cid, "start": t_start - elapsed,
                      "total": total, "dep": t_start + remaining}

    # ---------------- arrivals
    fixed_arr = fixed.get("arrivals")
    if fixed_arr is not None:
        arrivals = [(float(a), i) for i, a in enumerate(fixed_arr)
                    if t_start <= float(a) < t_stop]
        arrivals.sort(key=lambda x: x[0])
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

    fixed_svc = list(fixed.get("service") or []) if fixed.get("service") is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(fixed_svc):
            v = float(fixed_svc[svc_idx[0]])
            svc_idx[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    events = []
    dep_sojourns = []
    n_balk = 0
    s2_busy = [0.0]
    # Server 2 busy time accounting: track the time it last became busy within window
    s2_since = [t_start if servers[1] is not None else None]

    def start(k, t):
        a, cid = queue.pop(0)
        total = next_service()
        servers[k] = {"arr": a, "id": cid, "start": t, "total": total, "dep": t + total}
        if k == 1:
            s2_since[0] = t
        if record:
            events.append((t, "start", cid, k + 1))

    def rule_s1(t):
        if servers[0] is None and queue:
            start(0, t)

    def rule_s2(t):
        if servers[1] is None and len(queue) >= S2_THRESHOLD:
            start(1, t)

    # ---------------- start rules at t_start (pending starts in the given state)
    rule_s1(t_start)
    rule_s2(t_start)

    ai = 0
    while True:
        # next departure (Server 1 before Server 2 on ties)
        dk = None
        dt = math.inf
        for k in range(2):
            if servers[k] is not None and servers[k]["dep"] < dt:
                dt = servers[k]["dep"]
                dk = k
        at = arrivals[ai][0] if ai < len(arrivals) else math.inf
        t = min(dt, at)
        if t >= t_stop or t == math.inf:
            break
        if dt <= at:
            # departure from server dk
            s = servers[dk]
            servers[dk] = None
            dep_sojourns.append(dt - s["arr"])
            if dk == 1:
                s2_busy[0] += dt - s2_since[0]
                s2_since[0] = None
            if record:
                events.append((dt, "depart", s["id"], dk + 1))
            if dk == 0:
                rule_s1(dt)
                # Server 2 rule is only checked when Server 2 frees or a customer joins
            else:
                rule_s1(dt)
                rule_s2(dt)
        else:
            a, cid = arrivals[ai]
            ai += 1
            n_sys = len(queue) + sum(1 for s in servers if s is not None)
            if n_sys >= CAPACITY:
                n_balk += 1
                if record:
                    events.append((a, "balk", cid, None))
            else:
                queue.append([a, cid])
                if record:
                    events.append((a, "arrive", cid, None))
                rule_s1(a)
                rule_s2(a)

    if s2_since[0] is not None:
        s2_busy[0] += t_stop - s2_since[0]

    width = t_stop - t_start
    y1 = float(np.mean(dep_sojourns)) if dep_sojourns else float("nan")
    y2 = float(s2_busy[0] / width) if width > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": int(n_balk)}

    if record:
        out["events"] = events
        end_servers = []
        end_sids = []
        for k in range(2):
            s = servers[k]
            if s is None:
                end_servers.append(None)
                end_sids.append(None)
            else:
                end_servers.append({"arr": s["arr"], "elapsed": t_stop - s["start"],
                                    "total": s["total"]})
                end_sids.append(s["id"])
        out["state"] = {
            "queue": [a for a, _ in queue],
            "servers": end_servers,
            "ids": {"queue": [cid for _, cid in queue], "servers": end_sids},
        }
    return out
