"""Discrete-event simulator of the call centre (see CLAUDE.md, System description).

Entry point: simulate_period(state, period, fixed, rng, params=None,
                             t_start=0.0, t_stop=30.0, record=False)
"""
import json
import math
import os

import numpy as np
from scipy.stats import lognorm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

N_AGENTS = 3
INF = float("inf")


def _wait_threshold(m):
    """Rule 1 threshold T = max(1, 5 - 0.8 m), m = Premium starts since the most
    recent Standard start today (or since the day start if none)."""
    return max(1.0, 5.0 - 0.8 * m)


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _service_dist(params):
    return lognorm(s=float(params["service_sigma"]),
                   scale=math.exp(float(params["service_mu"])))


def _draw_service(params, rng):
    """Unconditional service requirement: lognormal, parameters on log scale."""
    z = rng.standard_normal()
    return math.exp(float(params["service_mu"]) + float(params["service_sigma"]) * z)


def _draw_remaining_total(e, params, rng):
    """Total requirement T drawn from the lognormal conditioned on T > e.

    U uniform on (F(e), 1), T = F^-1(U). If e == 0, F(e) = 0 and the draw is
    unconditional.
    """
    dist = _service_dist(params)
    fe = float(dist.cdf(e)) if e > 0 else 0.0
    u = fe + (1.0 - fe) * rng.random()
    if u >= 1.0:
        u = np.nextafter(1.0, 0.0)
    return float(dist.ppf(u))


def _choose_customer(queue, t, limit):
    """Apply the three ordered rules; remove and return the chosen customer.

    queue is in order of arrival. "Waited longest" of a type = earliest call time
    among waiting customers of that type. limit = rule 1 threshold T at instant t.
    """
    oldest_s = _oldest_index(queue, "S")
    oldest_p = _oldest_index(queue, "P")
    if oldest_s is not None and (t - queue[oldest_s]["arr"]) >= limit:
        idx = oldest_s                      # rule 1
    elif oldest_p is not None:
        idx = oldest_p                      # rule 2
    else:
        idx = oldest_s                      # rule 3 (no Premium waiting)
    return queue.pop(idx)


def _oldest_index(queue, cls):
    best = None
    for i, c in enumerate(queue):
        if c["cls"] != cls:
            continue
        if best is None or c["arr"] < queue[best]["arr"]:
            best = i                        # strict '<' keeps the first on ties
    return best


# ---------------------------------------------------------------------------
# main entry point
# ---------------------------------------------------------------------------

def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    t_start = float(t_start)
    t_stop = float(t_stop)
    period = int(period)

    # ----- initial state -------------------------------------------------
    queue = [{"id": None, "arr": float(c["arr"]), "cls": c["cls"]} for c in state["queue"]]
    ids = state.get("ids")
    if ids is None:
        q_ids = [-(i + 1) for i in range(len(queue))]
        s_ids_in = [(-100 - k) if state["servers"][k] is not None else None
                    for k in range(N_AGENTS)]
    else:
        q_ids = list(ids["queue"])
        s_ids_in = list(ids["servers"])
    for c, cid in zip(queue, q_ids):
        c["id"] = cid

    # m for rule 1: Premium starts since the most recent Standard start today
    # (since day start if none). Counter reset on each Standard start, incremented
    # on each Premium start; initialised from the day's earlier starts (oldest first).
    today = state.get("today") or {}
    p_since_s = 0
    for st in today.get("starts", []):
        if st[1] == "S":
            p_since_s = 0
        elif st[1] == "P":
            p_since_s += 1

    agents = [None] * N_AGENTS
    for k in range(N_AGENTS):
        s = state["servers"][k]
        if s is None:
            continue
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _draw_remaining_total(e, params, rng)
        else:
            total = float(total)
        agents[k] = {
            "id": s_ids_in[k],
            "cls": s["cls"],
            "arr": float(s["arr"]),
            "begin": t_start - e,          # start-of-service instant
            "total": total,
        }

    # ----- calls in the window ------------------------------------------
    fix_p = fixed.get("arrivals_premium")
    fix_s = fixed.get("arrivals_standard")
    calls = []   # (time, rank, cls, id); rank 0 = Premium (first on ties)
    if fix_p is not None and fix_s is not None:
        allc = [(float(t), 0, "P") for t in fix_p] + [(float(t), 1, "S") for t in fix_s]
        allc.sort(key=lambda x: (x[0], x[1]))
        for pos, (t, rank, cls) in enumerate(allc):
            if t_start <= t < t_stop:
                calls.append((t, rank, cls, pos))
    else:
        lam_p = _rate(params, "premium_rate", period)
        lam_s = _rate(params, "standard_rate", period)
        dur = max(0.0, t_stop - t_start)
        p_times = _window_times(fix_p, lam_p, dur, t_start, t_stop, rng)
        s_times = _window_times(fix_s, lam_s, dur, t_start, t_stop, rng)
        merged = [(t, 0, "P") for t in p_times] + [(t, 1, "S") for t in s_times]
        merged.sort(key=lambda x: (x[0], x[1]))
        for pos, (t, rank, cls) in enumerate(merged):
            calls.append((t, rank, cls, pos))
    ci = 0

    # ----- fixed service list --------------------------------------------
    fix_svc = fixed.get("service")
    svc_pos = 0

    events = []
    waits_p, waits_s = [], []

    def next_service_total():
        nonlocal svc_pos
        if fix_svc is not None and svc_pos < len(fix_svc):
            v = float(fix_svc[svc_pos])
            svc_pos += 1
            return v
        return _draw_service(params, rng)

    def start(k, cust, t):
        nonlocal p_since_s
        wait = t - cust["arr"]
        total = next_service_total()
        agents[k] = {"id": cust["id"], "cls": cust["cls"], "arr": cust["arr"],
                     "begin": t, "total": total}
        if cust["cls"] == "P":
            waits_p.append(wait)
            p_since_s += 1
        else:
            waits_s.append(wait)
            p_since_s = 0
        if record:
            events.append((t, "start", cust["id"], k + 1, cust["cls"]))

    def pick(t):
        # threshold T computed at the instant the agent becomes free
        return _choose_customer(queue, t, _wait_threshold(p_since_s))

    # A free agent with a non-empty queue cannot occur under the stated logic;
    # if the input state contains one, dispatch it at t_start so no one waits
    # forever at an idle agent.
    for k in range(N_AGENTS):
        if agents[k] is None and queue:
            start(k, pick(t_start), t_start)

    # ----- event loop -----------------------------------------------------
    while True:
        # next service completion (lowest agent number first on ties)
        comp_t, comp_k = INF, None
        for k in range(N_AGENTS):
            a = agents[k]
            if a is None:
                continue
            ct = max(a["begin"] + a["total"], t_start)
            if ct < comp_t:
                comp_t, comp_k = ct, k
        call_t = calls[ci][0] if ci < len(calls) else INF
        t_next = min(comp_t, call_t)
        if t_next >= t_stop or t_next == INF:
            break

        if comp_k is not None and comp_t <= call_t:
            # completions are processed before calls at the same instant
            a = agents[comp_k]
            if record:
                events.append((comp_t, "depart", a["id"], comp_k + 1, a["cls"]))
            agents[comp_k] = None
            if queue:
                start(comp_k, pick(comp_t), comp_t)
        else:
            t, _rank, cls, cid = calls[ci]
            ci += 1
            if record:
                events.append((t, "arrive", cid, None, cls))
            free = next((k for k in range(N_AGENTS) if agents[k] is None), None)
            cust = {"id": cid, "arr": t, "cls": cls}
            if free is not None:
                start(free, cust, t)
            else:
                queue.append(cust)

    # ----- outputs --------------------------------------------------------
    y1 = float(np.mean(waits_p)) if waits_p else float("nan")
    y2 = float(np.mean(waits_s)) if waits_s else float("nan")
    out = {"y": (y1, y2)}

    if record:
        servers_out, s_ids_out = [], []
        for k in range(N_AGENTS):
            a = agents[k]
            if a is None:
                servers_out.append(None)
                s_ids_out.append(None)
            else:
                servers_out.append({"arr": a["arr"], "cls": a["cls"],
                                    "elapsed": t_stop - a["begin"],
                                    "total": a["total"]})
                s_ids_out.append(a["id"])
        state_out = {
            "queue": [{"arr": c["arr"], "cls": c["cls"]} for c in queue],
            "servers": servers_out,
            "ids": {"queue": [c["id"] for c in queue], "servers": s_ids_out},
        }
        out["events"] = events
        out["state"] = state_out
    return out


def _rate(params, key, period):
    r = params[key][period]
    if r is None:
        raise ValueError(f"no fitted {key} for period {period}")
    return float(r)


def _window_times(fixed_list, lam, dur, t_start, t_stop, rng):
    """Arrival times of one type inside [t_start, t_stop).

    fixed_list given: use those times (arrivals before t_start are skipped).
    Otherwise: homogeneous Poisson with rate lam over the window.
    """
    if fixed_list is not None:
        return [float(t) for t in fixed_list if t_start <= float(t) < t_stop]
    if dur <= 0:
        return []
    n = rng.poisson(lam * dur)
    times = rng.uniform(t_start, t_stop, size=n)
    return sorted(float(t) for t in times)
