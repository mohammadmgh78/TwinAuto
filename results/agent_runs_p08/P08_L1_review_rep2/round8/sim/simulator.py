"""Discrete-event simulator of the call centre (3 agents, Premium/Standard queue).

Logic follows the System description exactly; see the comments on each rule.
Input models: Poisson arrivals by period, Weibull patience, lognormal service.
"""

import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

STD_PRIORITY_WAIT = 5.0   # rule 1: Standard customer waiting >= this is taken outright
STD_FIRST_MIN_WAIT = 2.0  # rule 2: Standard customer waiting >= this may be taken (prob p)
INF = float("inf")


# ---------------------------------------------------------------- input draws

def _patience_draw(rng, params, cls):
    """Unconditional Weibull(shape, scale) draw for type cls: X = scale * E**(1/shape)."""
    k = params["patience"][cls]["shape"]
    lam = params["patience"][cls]["scale"]
    return lam * rng.exponential() ** (1.0 / k)


def _patience_draw_given_exceeds(rng, params, cls, w):
    """Weibull draw for type cls conditioned on X > w.

    (X/lam)**k - (w/lam)**k is Exp(1) given X > w (memoryless property of the
    Weibull in the k-th power scale), so X = lam * (a + E)**(1/k), a = (w/lam)**k.
    """
    k = params["patience"][cls]["shape"]
    lam = params["patience"][cls]["scale"]
    if w <= 0:
        return _patience_draw(rng, params, cls)
    a = (w / lam) ** k
    return lam * (a + rng.exponential()) ** (1.0 / k)


def _service_draw(rng, params):
    s = params["service"]
    return float(rng.lognormal(mean=s["log_mean"], sigma=s["log_sd"]))


def _service_draw_given_exceeds(rng, params, e):
    """Lognormal draw conditioned on X > e, by inverse survival function.

    G(x) = P(X > x) = Phi(-(ln x - mu)/sigma). Draw p = G(e) * V with V ~ U(0,1)
    (uniform on (0, G(e))), then X = exp(mu - sigma * Phi^{-1}(p)).
    """
    if e <= 0:
        return _service_draw(rng, params)
    mu = params["service"]["log_mean"]
    sd = params["service"]["log_sd"]
    g_e = float(ndtr(-(math.log(e) - mu) / sd))
    v = rng.random()
    while v <= 0.0:
        v = rng.random()
    p = g_e * v
    if p <= 0.0:
        return e  # numerically exhausted tail; departs immediately after e
    return float(math.exp(mu - sd * float(ndtri(p))))


def _poisson_times(rng, rate, t0, t1):
    """Arrival times of a Poisson process of the given rate in [t0, t1)."""
    out = []
    if rate <= 0.0:
        return out
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        out.append(t)
    return out


# ------------------------------------------------------------------ helpers

def _build_arrivals(fixed_p, fixed_s, rate_p, rate_s, t_start, t_stop, rng, n_before):
    """Return the arrivals processed in [t_start, t_stop), sorted, as dicts.

    Each dict: time, cls, id, pidx (index into the type's patience list).
    Ties: Premium before Standard, then generation order.
    """
    both_fixed = fixed_p is not None and fixed_s is not None
    entries = []  # (time, class order, seq, cls, pidx)
    seq = 0
    for cls, fixed, rate in (("P", fixed_p, rate_p), ("S", fixed_s, rate_s)):
        order = 0 if cls == "P" else 1
        if fixed is not None:
            for k, t in enumerate(fixed):
                entries.append((float(t), order, seq, cls, k))
                seq += 1
    # simulated arrivals from t_start (drawn after fixed ones, P then S)
    for cls, fixed, rate in (("P", fixed_p, rate_p), ("S", fixed_s, rate_s)):
        if fixed is None:
            order = 0 if cls == "P" else 1
            times = _poisson_times(rng, rate, t_start, t_stop)
            for j, t in enumerate(times):
                entries.append((t, order, seq, cls, n_before[cls] + j))
                seq += 1
    entries.sort(key=lambda e: (e[0], e[1], e[2]))

    arrivals = []
    if both_fixed:
        # id = position among all arrivals of the period (before t_start included)
        for pos, (t, _o, _s, cls, pidx) in enumerate(entries):
            if t >= t_start:
                arrivals.append({"time": t, "cls": cls, "id": pos, "pidx": pidx})
    else:
        # numbering from 0 over arrivals from t_start on
        kept = [e for e in entries if e[0] >= t_start]
        for pos, (t, _o, _s, cls, pidx) in enumerate(kept):
            arrivals.append({"time": t, "cls": cls, "id": pos, "pidx": pidx})
    return arrivals


def _n_before_from_today(today, t_start):
    counts = {"P": 0, "S": 0}
    for t, cls in (today or {}).get("arrivals", []):
        if 0.0 <= t < t_start:
            counts[cls] += 1
    return counts


# --------------------------------------------------------------- simulator

def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    fixed_arr = {"P": fixed.get("arrivals_premium"), "S": fixed.get("arrivals_standard")}
    fixed_service = fixed.get("service")
    fixed_patience = fixed.get("patience")
    today = state.get("today")

    rate_p = params["arrival_rate"]["P"][period]
    rate_s = params["arrival_rate"]["S"][period]

    # number of arrivals of each type earlier in the period (patience index offset)
    if fixed_arr["P"] is not None or fixed_arr["S"] is not None:
        n_before = {"P": 0, "S": 0}
        for cls in ("P", "S"):
            if fixed_arr[cls] is not None:
                n_before[cls] = sum(1 for t in fixed_arr[cls] if t < t_start)
        n_before_today = _n_before_from_today(today, t_start)
        for cls in ("P", "S"):
            if fixed_arr[cls] is None:
                n_before[cls] = n_before_today[cls]
    else:
        n_before = _n_before_from_today(today, t_start)

    arrivals = _build_arrivals(fixed_arr["P"], fixed_arr["S"], rate_p, rate_s,
                               t_start, t_stop, rng, n_before)
    n_arr = len(arrivals)
    ai = 0

    # ----- state at t_start
    ids_in = state.get("ids") or {}
    queue_ids = ids_in.get("queue")
    server_ids = ids_in.get("servers")

    queue = []  # waiting customers, earliest arrival first
    for k, qc in enumerate(state.get("queue", [])):
        cid = queue_ids[k] if queue_ids is not None else -(k + 1)
        arr = float(qc["arr"])
        cust = {"id": cid, "cls": qc["cls"], "arr": arr, "pat_end": None, "agent": None}
        if "patience" in qc:
            p = qc["patience"]  # fixed to history: number, or None = never hangs up
            cust["pat_end"] = None if p is None else max(arr + float(p), t_start)
        else:
            x = _patience_draw_given_exceeds(rng, params, qc["cls"], t_start - arr)
            cust["pat_end"] = arr + x
        queue.append(cust)

    servers = [None, None, None]
    for i in range(3):
        s = state["servers"][i]
        if s is None:
            continue
        sid = server_ids[i] if server_ids is not None else -100 - i
        elapsed = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _service_draw_given_exceeds(rng, params, elapsed)
        total = float(total)
        start_abs = t_start - elapsed
        end = max(t_start + (total - elapsed), t_start)
        servers[i] = {"id": sid, "cls": s["cls"], "arr": float(s["arr"]),
                      "start": start_abs, "total": total, "end": end, "agent": i + 1}

    events = []
    starts = []   # (cls, wait)
    hangs = []    # (cls, wait)
    sv_ptr = 0    # index into fixed service list

    def _rec(t, ev, cid, agent, cls):
        if record:
            events.append((float(t), ev, cid, agent, cls))

    # previous queue customer of the day: the last start with wait > 0 before t_start
    # (from today's record), then updated by every queue start in the simulation.
    # None -> no earlier queue customer today -> p_P is used.
    prev_queue_cls = None
    for _t, cls_, _ag, w in (today or {}).get("starts", []):
        if w > 0:
            prev_queue_cls = cls_
    p_E = float(params["standard_first"]["p_E"])
    p_S = float(params["standard_first"]["p_S"])
    p_P = float(params["standard_first"]["p_P"])

    def _start(cust, i, t):
        nonlocal sv_ptr, prev_queue_cls
        if fixed_service is not None and sv_ptr < len(fixed_service):
            total = float(fixed_service[sv_ptr])
            sv_ptr += 1
        else:
            total = _service_draw(rng, params)
        cust["start"] = t
        cust["agent"] = i + 1
        cust["total"] = total
        cust["end"] = t + total
        servers[i] = cust
        wait = t - cust["arr"]
        starts.append((cust["cls"], wait))
        if wait > 0:  # a queue customer: becomes the previous queue customer
            prev_queue_cls = cust["cls"]
        _rec(t, "start", cust["id"], i + 1, cust["cls"])


    def _choose(t):
        """Queue rules (checked in order), at instant t. Returns queue index.

        first_s / first_p are the earliest arrivals of each type in the queue.
        """
        first_s = next((k for k, c in enumerate(queue) if c["cls"] == "S"), None)
        first_p = next((k for k, c in enumerate(queue) if c["cls"] == "P"), None)
        if first_s is not None:
            wait_s = t - queue[first_s]["arr"]
            # 1. Standard customer who has waited longest, waiting >= 5 min: take him
            if wait_s >= STD_PRIORITY_WAIT:
                return first_s
            # 2. Standard customer waiting >= 2 min and a Premium waiting: take the
            #    Standard with probability p (one draw each time this rule applies),
            #    otherwise continue with rule 3
            if wait_s >= STD_FIRST_MIN_WAIT and first_p is not None:
                if period <= 2:
                    p = p_E
                else:
                    p = p_S if prev_queue_cls == "S" else p_P
                if rng.random() < p:
                    return first_s
        # 3. Premium customer who has waited longest
        if first_p is not None:
            return first_p
        # 4. Standard customer who has waited longest
        return first_s

    # ----- event loop
    while True:
        cands = [INF]
        if ai < n_arr:
            cands.append(arrivals[ai]["time"])
        for c in queue:
            if c["pat_end"] is not None:
                cands.append(c["pat_end"])
        for s in servers:
            if s is not None:
                cands.append(s["end"])
        t = min(cands)
        if t >= t_stop or t == INF:
            break

        # 1. hang-ups whose patience is reached at t
        k = 0
        while k < len(queue):
            c = queue[k]
            if c["pat_end"] is not None and c["pat_end"] <= t:
                queue.pop(k)
                hangs.append((c["cls"], t - c["arr"]))
                _rec(t, "hangup", c["id"], None, c["cls"])
            else:
                k += 1

        # 2. departures in agent order; each freed agent takes from the queue
        for i in range(3):
            s = servers[i]
            if s is not None and s["end"] <= t:
                _rec(t, "depart", s["id"], i + 1, s["cls"])
                servers[i] = None
                if queue:
                    idx = _choose(t)
                    cust = queue.pop(idx)
                    _start(cust, i, t)

        # 3. arrivals at t (Premium before Standard, ties kept in order)
        while ai < n_arr and arrivals[ai]["time"] <= t:
            a = arrivals[ai]
            ai += 1
            cls = a["cls"]
            cust = {"id": a["id"], "cls": cls, "arr": t, "pat_end": None, "agent": None}
            _rec(t, "arrive", cust["id"], None, cls)
            # patience drawn when the customer calls
            p_list = fixed_patience.get(cls) if fixed_patience else None
            if p_list is not None and a["pidx"] < len(p_list):
                p = p_list[a["pidx"]]
                cust["pat_end"] = None if p is None else t + float(p)
            else:
                cust["pat_end"] = t + _patience_draw(rng, params, cls)
            idle = next((i for i in range(3) if servers[i] is None), None)
            if idle is not None:
                _start(cust, idle, t)  # wait 0
            else:
                queue.append(cust)

    # ----- outputs over [t_start, t_stop)
    def _mean_wait(cls):
        w = [wt for c, wt in starts if c == cls]
        return float(np.mean(w)) if w else float("nan")

    def _hang_share(cls):
        n_s = sum(1 for c, _ in starts if c == cls)
        n_h = sum(1 for c, _ in hangs if c == cls)
        return n_h / (n_s + n_h) if (n_s + n_h) > 0 else float("nan")

    y = (_mean_wait("P"), _mean_wait("S"), _hang_share("P"), _hang_share("S"))
    out = {"y": y}

    if record:
        out["events"] = events
        out["state"] = {
            "queue": [{"arr": c["arr"], "cls": c["cls"]} for c in queue],
            "servers": [
                None if s is None else {
                    "arr": s["arr"], "cls": s["cls"],
                    "elapsed": t_stop - s["start"], "total": s["total"]}
                for s in servers
            ],
            "ids": {"queue": [c["id"] for c in queue],
                    "servers": [None if s is None else s["id"] for s in servers]},
        }
    return out
