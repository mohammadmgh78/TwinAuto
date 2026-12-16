"""Discrete-event simulator of the three-agent call centre (Premium / Standard).

Implements the System description exactly:
  - arrival rule, non-preemptive service, freeing rule with the 5-minute
    Standard check, queue discipline;
  - processing order at equal times: service completions (agent 1, 2, 3, each
    applying the freeing rule), then arrivals (Premium before Standard);
  - input models: piecewise-constant Poisson arrivals per period, lognormal
    service requirements, conditional lognormal draw for customers already in
    service with unknown total.
"""

import json
import math
import os

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

_INF = float("inf")
_NAN = float("nan")
_CLS_ORDER = {"P": 0, "S": 1}  # Premium first when arrivals coincide


# ---------------------------------------------------------------- random draws

def _draw_service(rng, mu, sigma):
    """Ordinary lognormal service requirement S = exp(mu + sigma * Z)."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_total_given_elapsed(rng, mu, sigma, e):
    """Total requirement S drawn from the lognormal conditioned on S > e.

    S = F^-1(F(e) + U (1 - F(e))), U ~ Uniform(0, 1), with F the lognormal cdf.
    Evaluated through the standard-normal survival function for accuracy:
    with z_e = (ln e - mu)/sigma and Sbar = 1 - Phi(z_e), the argument
    F(e) + U(1 - F(e)) equals 1 - Sbar (1 - U), so z = Phi^-1(...) = isf(Sbar (1 - U)).
    """
    if e <= 0.0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    sbar = float(norm.sf(z_e))
    u = rng.random()
    tail = sbar * (1.0 - u)
    if tail <= 0.0:
        # Conditional mass beyond e is below double precision; the remaining
        # time is effectively zero.
        return e
    z = float(norm.isf(tail))
    return max(math.exp(mu + sigma * z), e)


def _sample_arrivals(rng, rate, t0, t1):
    """Poisson arrivals with constant rate on [t0, t1): count, then uniform times."""
    n = int(rng.poisson(rate * (t1 - t0)))
    if n == 0:
        return []
    return sorted(float(t) for t in t0 + (t1 - t0) * rng.random(n))


# ------------------------------------------------------------------ queue rule

def _select_from_queue(queue, t):
    """Freeing rule. queue is in arrival order (earliest first). Returns the
    index of the customer to take, or None if the queue is empty."""
    if not queue:
        return None
    s_idx = None
    p_idx = None
    n_s = 0
    for i, c in enumerate(queue):
        if c["cls"] == "S":
            n_s += 1
            if s_idx is None:
                s_idx = i
        elif c["cls"] == "P" and p_idx is None:
            p_idx = i
    # 1. Longest-waiting Standard has waited >= 5 - 0.5 * n_S minutes at time t,
    #    where n_S is the number of Standard customers waiting (including it).
    if s_idx is not None and (t - queue[s_idx]["arr"]) >= 5.0 - 0.5 * n_s:
        return s_idx
    # 2. Otherwise the longest-waiting Premium.
    if p_idx is not None:
        return p_idx
    # 3. Otherwise the longest-waiting Standard.
    return s_idx


# ------------------------------------------------------------------- simulator

def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["service"]["mu"])
    sigma = float(p["service"]["sigma"])
    rates = p["arrival_rate"]
    period = int(period)
    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fa = {"P": fixed.get("arrivals_premium"), "S": fixed.get("arrivals_standard")}
    svc_fixed = list(fixed.get("service") or [])
    svc_ptr = [0]

    def next_service_requirement():
        if svc_ptr[0] < len(svc_fixed):
            v = float(svc_fixed[svc_ptr[0]])
            svc_ptr[0] += 1
            return v
        return _draw_service(rng, mu, sigma)

    # ---- arrivals in [t_start, t_stop): list of (time, cls, customer id)
    both_fixed = fa["P"] is not None and fa["S"] is not None
    if both_fixed:
        # Ids: position among all arrivals of the period, in order of time.
        full = sorted(
            [(float(t), _CLS_ORDER["P"], "P") for t in fa["P"]]
            + [(float(t), _CLS_ORDER["S"], "S") for t in fa["S"]],
            key=lambda x: (x[0], x[1]),
        )
        arrivals = [
            (t, cls, idx)
            for idx, (t, _, cls) in enumerate(full)
            if t_start <= t < t_stop
        ]
    else:
        pending = []
        for cls in ("P", "S"):
            if fa[cls] is not None:
                times = [float(t) for t in fa[cls] if t_start <= float(t) < t_stop]
            else:
                times = _sample_arrivals(rng, float(rates[cls][period]), t_start, t_stop)
            pending.extend((t, _CLS_ORDER[cls], cls) for t in times)
        pending.sort(key=lambda x: (x[0], x[1]))
        arrivals = [(t, cls, idx) for idx, (t, _, cls) in enumerate(pending)]

    # ---- initial state
    st_ids = (state.get("ids") or {}) if isinstance(state, dict) else {}
    q_ids = st_ids.get("queue")
    s_ids = st_ids.get("servers")

    queue = []
    for i, c in enumerate(state.get("queue") or []):
        cid = q_ids[i] if q_ids is not None else -(i + 1)
        queue.append({"id": cid, "arr": float(c["arr"]), "cls": c["cls"]})

    agents = [None, None, None]
    for k in range(3):
        s = state["servers"][k]
        if s is None:
            continue
        cid = s_ids[k] if s_ids is not None else -100 - k
        e = float(s["elapsed"])
        if s.get("total") is not None:
            total = float(s["total"])
        else:
            total = _draw_total_given_elapsed(rng, mu, sigma, e)
        total = max(total, e)
        agents[k] = {
            "id": cid,
            "arr": float(s["arr"]),
            "cls": s["cls"],
            "start": t_start - e,
            "total": total,
            "dep": t_start + max(total - e, 0.0),
        }

    # ---- event loop
    events = []
    y_waits = {"P": [], "S": []}
    ai = 0
    n_arr = len(arrivals)

    while True:
        # next service completion: earliest departure, lowest agent number on ties
        tc, ca = _INF, None
        for k in range(3):
            c = agents[k]
            if c is not None and c["dep"] < tc:
                tc, ca = c["dep"], k
        ta = arrivals[ai][0] if ai < n_arr else _INF
        t = min(tc, ta)
        if t == _INF or t >= t_stop:
            break

        if tc <= ta:
            # --- service completion on agent ca at time t
            c = agents[ca]
            agents[ca] = None
            if record:
                events.append((t, "depart", c["id"], ca + 1, c["cls"]))
            # freeing rule
            qi = _select_from_queue(queue, t)
            if qi is not None:
                nxt = queue.pop(qi)
                total = next_service_requirement()
                agents[ca] = {
                    "id": nxt["id"], "arr": nxt["arr"], "cls": nxt["cls"],
                    "start": t, "total": total, "dep": t + total,
                }
                y_waits[nxt["cls"]].append(t - nxt["arr"])
                if record:
                    events.append((t, "start", nxt["id"], ca + 1, nxt["cls"]))
        else:
            # --- arrival (Premium before Standard at equal times)
            _, cls, cid = arrivals[ai]
            ai += 1
            if record:
                events.append((t, "arrive", cid, None, cls))
            idle = next((k for k in range(3) if agents[k] is None), None)
            if idle is not None:
                total = next_service_requirement()
                agents[idle] = {
                    "id": cid, "arr": t, "cls": cls,
                    "start": t, "total": total, "dep": t + total,
                }
                y_waits[cls].append(0.0)
                if record:
                    events.append((t, "start", cid, idle + 1, cls))
            else:
                queue.append({"id": cid, "arr": t, "cls": cls})

    # ---- outputs
    def _mean(v):
        return float(np.mean(v)) if v else _NAN

    out = {"y": (_mean(y_waits["P"]), _mean(y_waits["S"]))}

    if record:
        q_out = [{"arr": c["arr"], "cls": c["cls"]} for c in queue]
        servers_out, servers_ids = [], []
        for k in range(3):
            c = agents[k]
            if c is None:
                servers_out.append(None)
                servers_ids.append(None)
            else:
                servers_out.append({
                    "arr": c["arr"],
                    "cls": c["cls"],
                    "elapsed": t_stop - c["start"],
                    "total": c["total"],
                })
                servers_ids.append(c["id"])
        out["events"] = events
        out["state"] = {
            "queue": q_out,
            "servers": servers_out,
            "ids": {"queue": [c["id"] for c in queue], "servers": servers_ids},
        }
    return out
