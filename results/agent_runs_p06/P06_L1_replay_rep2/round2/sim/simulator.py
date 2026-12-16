"""Discrete-event simulation of the three-agent call centre.

Implements the System description in CLAUDE.md. Parameters come from
fit() (sim/params.json by default). All randomness comes from the rng argument.
"""
import heapq
import itertools
import json
import math
import os
from statistics import NormalDist

WAIT_LIMIT = 5.0   # minutes: rule 1 threshold is WAIT_LIMIT - n_S / 2
N_AGENTS = 3

_NORM = NormalDist()
_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

_NAN = float("nan")


def _remaining_given_elapsed(e, mu, sigma, rng):
    """Input model 5: X ~ lognormal conditioned on X > e, remaining = X - e."""
    F = _NORM.cdf((math.log(e) - mu) / sigma) if e > 0 else 0.0
    U = rng.uniform(F, 1.0)
    U = min(max(U, 1e-300), 1.0 - 1e-16)  # guard the endpoints numerically
    X = math.exp(mu + sigma * _NORM.inv_cdf(U))
    return max(X - e, 0.0)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["mu"])
    sigma = float(p["sigma"])
    lam_P = float(p["lambda_P"][period])
    lam_S = float(p["lambda_S"][period])

    fixed = fixed or {}
    fx_P = fixed.get("arrivals_premium")
    fx_S = fixed.get("arrivals_standard")
    fx_svc = fixed.get("service")

    t_start = float(t_start)
    t_stop = float(t_stop)

    ids_in = state.get("ids") or {}
    q_ids_in = ids_in.get("queue")
    s_ids_in = ids_in.get("servers")

    seq = itertools.count()
    heap = []  # entries: (time, rank, sub, seq, payload); rank 0 = departure, 1 = arrival
    events = []
    starts = []  # (start_time, cls, wait) for every customer starting service

    # ---- waiting queue (in order of arrival) -----------------------------
    queue = []
    for k, c in enumerate(state["queue"]):
        cid = q_ids_in[k] if q_ids_in is not None else -(k + 1)
        queue.append({"arr": float(c["arr"]), "cls": c["cls"], "id": cid})

    # ---- agents -----------------------------------------------------------
    # agent record: id, arr, cls, begin (service start, may be before t_start),
    #               total (full requirement), end (departure time)
    agents = [None] * N_AGENTS

    # ---- arrivals ---------------------------------------------------------
    def _times(fx, lam):
        if fx is not None:
            return sorted(float(t) for t in fx)
        out = []
        if lam <= 0.0:
            return out
        t = t_start
        while True:
            t += rng.exponential(1.0 / lam)
            if t >= t_stop:
                break
            out.append(t)
        return out

    # Simulated arrivals are drawn from t_start on; fixed arrivals are the whole period.
    P_times = _times(fx_P, lam_P)
    S_times = _times(fx_S, lam_S)
    merged = [(t, 0, "P") for t in P_times] + [(t, 1, "S") for t in S_times]
    merged.sort(key=lambda x: (x[0], x[1]))  # Premium first at equal times

    whole_period_ids = fx_P is not None and fx_S is not None
    arrivals = []  # (time, cls, id)
    if whole_period_ids:
        # id = position among all arrivals of the period (before filtering)
        for pos, (t, _, cls) in enumerate(merged):
            if t_start <= t < t_stop:
                arrivals.append((t, cls, pos))
    else:
        k = 0
        for t, _, cls in merged:
            if t_start <= t < t_stop:
                arrivals.append((t, cls, k))
                k += 1

    # ---- service requirements ---------------------------------------------
    svc_ptr = [0]

    def draw_service():
        if fx_svc is not None and svc_ptr[0] < len(fx_svc):
            v = float(fx_svc[svc_ptr[0]])
            svc_ptr[0] += 1
            return v
        return math.exp(mu + sigma * rng.standard_normal())

    def start(cust, a, t):
        total = draw_service()
        end = t + total
        agents[a] = {"id": cust["id"], "arr": cust["arr"], "cls": cust["cls"],
                     "begin": t, "total": total, "end": end}
        starts.append((t, cust["cls"], t - cust["arr"]))
        if record:
            events.append((t, "start", cust["id"], a + 1, cust["cls"]))
        heapq.heappush(heap, (end, 0, a + 1, next(seq), ("depart", a)))

    def take_from_queue(t):
        first_S = next((k for k, c in enumerate(queue) if c["cls"] == "S"), None)
        # Rule 1: threshold is 5 - n_S/2, n_S = all Standard customers in the queue now
        n_S = sum(1 for c in queue if c["cls"] == "S")
        if first_S is not None and t - queue[first_S]["arr"] >= WAIT_LIMIT - n_S / 2.0:
            return queue.pop(first_S)
        first_P = next((k for k, c in enumerate(queue) if c["cls"] == "P"), None)
        if first_P is not None:
            return queue.pop(first_P)
        return queue.pop(first_S)

    # ---- initial state ----------------------------------------------------
    for a in range(N_AGENTS):
        s = state["servers"][a]
        if s is None:
            continue
        e = float(s["elapsed"])
        if s.get("total") is not None:
            total = float(s["total"])
        else:
            total = e + _remaining_given_elapsed(e, mu, sigma, rng)
        cid = s_ids_in[a] if s_ids_in is not None and s_ids_in[a] is not None else -100 - a
        # end = t_start + (total - e) so that a zero remaining time is exactly t_start
        end = t_start + (total - e)
        agents[a] = {"id": cid, "arr": float(s["arr"]), "cls": s["cls"],
                     "begin": t_start - e, "total": total, "end": end}
        heapq.heappush(heap, (end, 0, a + 1, next(seq), ("depart", a)))

    # arrivals: Premium before Standard at the same instant, then in order
    for t, cls, cid in arrivals:
        heapq.heappush(heap, (t, 1, 0 if cls == "P" else 1, next(seq), ("arrive", cid, cls)))

    # ---- event loop -------------------------------------------------------
    while heap and heap[0][0] < t_stop:
        t, _, _, _, payload = heapq.heappop(heap)
        if payload[0] == "depart":
            a = payload[1]
            ag = agents[a]
            agents[a] = None
            if record:
                events.append((t, "depart", ag["id"], a + 1, ag["cls"]))
            if queue:
                start(take_from_queue(t), a, t)
        else:
            _, cid, cls = payload
            if record:
                events.append((t, "arrive", cid, None, cls))
            cust = {"arr": t, "cls": cls, "id": cid}
            free = next((a for a in range(N_AGENTS) if agents[a] is None), None)
            if free is not None:
                start(cust, free, t)
            else:
                queue.append(cust)

    # ---- outputs ----------------------------------------------------------
    def _mean_wait(cls):
        w = [wait for (_, c, wait) in starts if c == cls]
        return sum(w) / len(w) if w else _NAN

    y = (_mean_wait("P"), _mean_wait("S"))
    result = {"y": y}

    if record:
        srv = []
        srv_ids = []
        for a in range(N_AGENTS):
            ag = agents[a]
            if ag is None:
                srv.append(None)
                srv_ids.append(None)
            else:
                srv.append({"arr": ag["arr"], "cls": ag["cls"],
                            "elapsed": t_stop - ag["begin"], "total": ag["total"]})
                srv_ids.append(ag["id"])
        result["events"] = events
        result["state"] = {
            "queue": [{"arr": c["arr"], "cls": c["cls"]} for c in queue],
            "servers": srv,
            "ids": {"queue": [c["id"] for c in queue], "servers": srv_ids},
        }
    return result
