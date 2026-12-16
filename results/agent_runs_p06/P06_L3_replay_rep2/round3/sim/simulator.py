"""Discrete-event simulator of the three-agent call centre.

Implements the System description in CLAUDE.md exactly:
  Rule A (arrival), Rule B (agent becomes free, with the 5-minute Standard rule),
  Rule C (service), the same-instant processing order (departures first, by agent
  number; then arrivals, Premium before Standard on ties), and the output definitions.
"""

import heapq
import json
import math
import os

from scipy.special import log_ndtr, ndtri_exp

PERIOD_MINUTES = 30.0
N_AGENTS = 3
STANDARD_WAIT_LIMIT = 5.0  # minutes, Rule B 1

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load_default_params():
    with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as f:
        return json.load(f)


# Loaded once at import, as required by the interface.
_DEFAULT_PARAMS = _load_default_params()


class _Cust:
    __slots__ = ("id", "arr", "cls", "agent", "svc_begin", "total", "end")

    def __init__(self, cid, arr, cls):
        self.id = cid
        self.arr = arr
        self.cls = cls
        self.agent = None
        self.svc_begin = None  # time service began (may be before t_start)
        self.total = None      # full service requirement, once known
        self.end = None        # departure time, once in service


def _draw_lognormal(rng, m, s):
    """Service requirement S = exp(m + s*Z), Z standard normal."""
    return math.exp(m + s * rng.standard_normal())


def _draw_lognormal_above(rng, m, s, e):
    """Total requirement S ~ LN(m, s) conditioned on S > e (e >= 0).
    Inverse-CDF on the upper tail: with Z = (ln S - m)/s, Z | Z > z_e has
    Z = -Phi^{-1}(v * P(Z > z_e)), v ~ U(0, 1]. Computed in log space."""
    if e <= 0.0:
        return _draw_lognormal(rng, m, s)
    z_e = (math.log(e) - m) / s
    log_q = float(log_ndtr(-z_e))             # log P(Z > z_e)
    v = 1.0 - rng.random()                    # in (0, 1]
    z = -float(ndtri_exp(log_q + math.log(v)))
    return math.exp(m + s * z)


def _poisson_times(rng, lam, t0, t1):
    """Arrival times of a homogeneous Poisson process of rate lam in [t0, t1)."""
    out = []
    if lam <= 0.0 or t1 <= t0:
        return out
    t = t0
    while True:
        t += rng.exponential(1.0 / lam)
        if t >= t1:
            break
        out.append(t)
    return out


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    m_ln = float(params["m"])
    s_ln = float(params["s"])
    lam_p = float(params["lambda_P"][period])
    lam_s = float(params["lambda_S"][period])
    fixed = fixed or {}
    fx_p = fixed.get("arrivals_premium")
    fx_s = fixed.get("arrivals_standard")
    fx_svc = fixed.get("service")
    svc_pos = 0

    events = [] if record else None

    # ------------------------------------------------------------------
    # Starting state: queue and agents, with customer ids.
    # ------------------------------------------------------------------
    st_ids = state.get("ids") or {}
    q_ids = st_ids.get("queue")
    s_ids = st_ids.get("servers")
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(state["queue"]))]
    if s_ids is None:
        s_ids = [(-100 - a) if state["servers"][a] is not None else None
                 for a in range(N_AGENTS)]

    queue = []
    for i, c in enumerate(state["queue"]):
        queue.append(_Cust(q_ids[i], float(c["arr"]), c["cls"]))

    agent_cust = [None] * N_AGENTS  # index a-1 -> customer or None
    dep_heap = []                   # (end_time, agent_number)
    for a in range(N_AGENTS):
        s = state["servers"][a]
        if s is None:
            continue
        cust = _Cust(s_ids[a], float(s["arr"]), s["cls"])
        cust.agent = a + 1
        elapsed = float(s["elapsed"])
        cust.svc_begin = t_start - elapsed
        if s.get("total") is None:
            # Total requirement drawn from LN(m, s) conditioned on S > elapsed;
            # remaining service is S - elapsed.
            total = _draw_lognormal_above(rng, m_ln, s_ln, elapsed)
            cust.total = total
            cust.end = t_start + (total - elapsed)
        else:
            cust.total = float(s["total"])
            cust.end = t_start + (cust.total - elapsed)
        agent_cust[a] = cust
        heapq.heappush(dep_heap, (cust.end, a + 1))

    # ------------------------------------------------------------------
    # Arrivals in [t_start, t_stop), with ids.
    # ------------------------------------------------------------------
    both_fixed = fx_p is not None and fx_s is not None
    if both_fixed:
        # Ids are positions among all arrivals of the period (before filtering).
        merged = [(float(t), 0, i) for i, t in enumerate(fx_p)]
        merged += [(float(t), 1, i) for i, t in enumerate(fx_s)]
        merged.sort()
        arr_items = []
        for pos, (t, rank, _) in enumerate(merged):
            if t_start <= t < t_stop:
                arr_items.append((t, "P" if rank == 0 else "S", pos))
    else:
        t1 = min(t_stop, PERIOD_MINUTES)
        if fx_p is not None:
            p_times = [float(t) for t in fx_p if t_start <= float(t) < t_stop]
        else:
            p_times = _poisson_times(rng, lam_p, t_start, t1)
        if fx_s is not None:
            s_times = [float(t) for t in fx_s if t_start <= float(t) < t_stop]
        else:
            s_times = _poisson_times(rng, lam_s, t_start, t1)
        merged = [(t, 0, i) for i, t in enumerate(p_times)]
        merged += [(t, 1, i) for i, t in enumerate(s_times)]
        merged.sort()
        arr_items = [(t, "P" if rank == 0 else "S", pos)
                     for pos, (t, rank, _) in enumerate(merged)]

    ai = 0  # pointer into arr_items

    # ------------------------------------------------------------------
    # Helpers implementing Rules B and C.
    # ------------------------------------------------------------------
    waits_p = []
    waits_s = []

    def next_service():
        nonlocal svc_pos
        if fx_svc is not None and svc_pos < len(fx_svc):
            v = float(fx_svc[svc_pos])
            svc_pos += 1
            return v
        return _draw_lognormal(rng, m_ln, s_ln)

    def start_service(cust, agent_no, t):
        cust.agent = agent_no
        cust.svc_begin = t
        s = next_service()
        cust.total = s
        cust.end = t + s
        agent_cust[agent_no - 1] = cust
        heapq.heappush(dep_heap, (cust.end, agent_no))
        wait = t - cust.arr
        if cust.cls == "P":
            waits_p.append(wait)
        else:
            waits_s.append(wait)
        if record:
            events.append((t, "start", cust.id, agent_no, cust.cls))

    def pick_from_queue(t):
        """Rule B: index in queue of the customer to take at time t (queue non-empty)."""
        best_s = None  # earliest-arriving Standard (first in queue on ties)
        best_p = None  # earliest-arriving Premium (first in queue on ties)
        n_s = 0        # Standard customers waiting, before anyone leaves
        for i, c in enumerate(queue):
            if c.cls == "S":
                n_s += 1
                if best_s is None or c.arr < queue[best_s].arr:
                    best_s = i
            else:
                if best_p is None or c.arr < queue[best_p].arr:
                    best_p = i
        # Rule B 1: threshold 5.0 - 0.5 * n, n = Standard customers waiting.
        if best_s is not None and (t - queue[best_s].arr) >= STANDARD_WAIT_LIMIT - 0.5 * n_s:
            return best_s
        # Rule B 2: Premium who has waited longest (earliest arrival).
        if best_p is not None:
            return best_p
        # Rule B 3: earliest Standard.
        return best_s

    # ------------------------------------------------------------------
    # Event loop.
    # Departures at time t are processed before arrivals at t; departures at the
    # same instant in increasing agent number (heap key (time, agent)).
    # ------------------------------------------------------------------
    while True:
        next_dep = dep_heap[0][0] if dep_heap else math.inf
        next_arr = arr_items[ai][0] if ai < len(arr_items) else math.inf
        if next_dep == math.inf and next_arr == math.inf:
            break
        if next_dep <= next_arr:
            t = next_dep
            if t >= t_stop:
                break
            _, a = heapq.heappop(dep_heap)
            cust = agent_cust[a - 1]
            agent_cust[a - 1] = None
            if record:
                events.append((t, "depart", cust.id, a, cust.cls))
            # Rule B: agent a becomes free.
            if queue:
                idx = pick_from_queue(t)
                nxt = queue.pop(idx)
                start_service(nxt, a, t)
        else:
            t = next_arr
            if t >= t_stop:
                break
            _, cls, cid = arr_items[ai]
            ai += 1
            new = _Cust(cid, t, cls)
            if record:
                events.append((t, "arrive", cid, None, cls))
            # Rule A: arrival.
            free = None
            for a in range(N_AGENTS):
                if agent_cust[a] is None:
                    free = a + 1
                    break
            if free is not None:
                start_service(new, free, t)
            else:
                queue.append(new)

    # ------------------------------------------------------------------
    # Outputs over [t_start, t_stop).
    # ------------------------------------------------------------------
    y1 = (sum(waits_p) / len(waits_p)) if waits_p else float("nan")
    y2 = (sum(waits_s) / len(waits_s)) if waits_s else float("nan")
    result = {"y": (y1, y2)}

    if record:
        q_sorted = sorted(queue, key=lambda c: c.arr)  # stable: keeps join order on ties
        end_state = {
            "queue": [{"arr": c.arr, "cls": c.cls} for c in q_sorted],
            "servers": [],
            "ids": {"queue": [c.id for c in q_sorted], "servers": []},
        }
        for a in range(N_AGENTS):
            c = agent_cust[a]
            if c is None:
                end_state["servers"].append(None)
                end_state["ids"]["servers"].append(None)
            else:
                end_state["servers"].append({
                    "arr": c.arr,
                    "cls": c.cls,
                    "elapsed": t_stop - c.svc_begin,
                    "total": c.total,
                })
                end_state["ids"]["servers"].append(c.id)
        result["events"] = events
        result["state"] = end_state

    return result
