"""Discrete-event simulation of the two-server help desk (see the System description).

Entry point: simulate_period(state, period, fixed, rng, params=None, t_start, t_stop, record).
"""

import json
import math
import os
from collections import deque

from scipy.stats import gamma as gamma_dist

_HERE = os.path.dirname(os.path.abspath(__file__))
_CAPACITY = 8          # max customers in the system (waiting + in service)
_S2_MIN_QUEUE = 3      # Server 2 starts only if at least this many are waiting (incl. a just-joined customer)


def _load_default_params():
    with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as f:
        return json.load(f)


_DEFAULT_PARAMS = _load_default_params()   # loaded once at import


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    fixed_arrivals = fixed.get("arrivals")
    fixed_service = fixed.get("service")

    t_start = float(t_start)
    t_stop = float(t_stop)

    shape = params["service_shape"]   # gamma shape k
    scale = params["service_scale"]   # gamma scale theta (minutes)
    lam = params["arrival_rates"][period]
    if shape is None or scale is None:
        raise ValueError("gamma service parameters are not estimated in params")
    if fixed_arrivals is None and lam is None:
        raise ValueError(f"arrival rate for period {period} is not estimated in params")

    # ------------------------------------------------------------------ helpers
    def draw_service():
        """Full requirement for a customer who starts service in the window."""
        if fixed_service is not None and svc_ptr[0] < len(fixed_service):
            value = float(fixed_service[svc_ptr[0]])
            svc_ptr[0] += 1
            return value
        return rng.gamma(shape, scale)

    def draw_full_above(e):
        """Full requirement T drawn from the gamma distribution restricted to T > e.
        Inverse-distribution sampling: T = F^{-1}(1 - u*S(e)) with u ~ U(0,1], S = 1 - F.
        Falls back to rejection sampling if S(e) underflows."""
        tail = gamma_dist.sf(e, shape, scale=scale)
        if tail > 1e-300:
            q = (1.0 - rng.random()) * tail           # in (0, tail]
            T = float(gamma_dist.isf(q, shape, scale=scale))
            if T > e:
                return T
        while True:
            T = float(rng.gamma(shape, scale))
            if T > e:
                return T

    def start_service(k, cust, t):
        """k: 0 for Server 1, 1 for Server 2."""
        s = draw_service()
        cust["start"] = t
        cust["total"] = s
        cust["depart"] = t + s
        servers[k] = cust
        events.append((t, "start", cust["id"], k + 1))

    def start_rules(t):
        # Server 1 rule first, then Server 2 rule.
        if servers[0] is None and queue:
            start_service(0, queue.popleft(), t)
        if servers[1] is None and len(queue) >= _S2_MIN_QUEUE:
            start_service(1, queue.popleft(), t)

    def next_simulated_arrival(after):
        """Time of the next simulated arrival after `after` (inf if beyond t_stop)."""
        if lam is None or lam <= 0.0:
            return math.inf
        t = after + rng.exponential(1.0 / lam)
        return t if t < t_stop else math.inf

    # ------------------------------------------------------ arrivals source
    if fixed_arrivals is not None:
        # Whole-period list; id = position in the list. Keep those in [t_start, t_stop).
        fixed_list = sorted(
            ((float(t), i) for i, t in enumerate(fixed_arrivals)
             if t_start <= float(t) < t_stop),
            key=lambda x: (x[0], x[1]),
        )
        fixed_pos = [0]

        def next_arrival():
            if fixed_pos[0] < len(fixed_list):
                t, i = fixed_list[fixed_pos[0]]
                fixed_pos[0] += 1
                return t, i
            return math.inf, None

        arr_t, arr_id = next_arrival()
    else:
        sim_counter = [0]
        first = next_simulated_arrival(t_start)
        arr_t, arr_id = first, (0 if first < math.inf else None)
        sim_counter[0] = 1 if first < math.inf else 0

        def next_arrival_sim():
            nonlocal arr_t
            # Called after the current simulated arrival has been processed.
            t = next_simulated_arrival(arr_t)
            cid = sim_counter[0]
            sim_counter[0] += 1
            return t, cid

    # ------------------------------------------------------------ initial state
    queue = deque()
    servers = [None, None]
    events = []
    svc_ptr = [0]

    qids = None
    sids = [None, None]
    ids = state.get("ids")
    if ids is not None:
        qids = ids.get("queue")
        sids = list(ids.get("servers", [None, None]))

    for i, a in enumerate(state.get("queue", [])):
        cid = qids[i] if qids is not None else -(i + 1)
        queue.append({"id": cid, "arr": float(a)})

    init_servers = state.get("servers", [None, None])
    for k in (0, 1):
        s = init_servers[k]
        if s is None:
            continue
        cid = sids[k] if sids[k] is not None else (-100 - k)
        e = float(s["elapsed"])
        start = t_start - e
        T = s.get("total")
        if T is None:
            # Full requirement drawn from gamma restricted to > e; departs at t_start + (T - e).
            total = draw_full_above(e)
            depart = t_start + (total - e)
        else:
            total = float(T)
            depart = start + total
        if depart < t_start:
            # Inconsistent input (service already finished before t_start): depart at t_start.
            depart = t_start
        servers[k] = {"id": cid, "arr": float(s["arr"]), "start": start,
                      "total": total, "depart": depart}

    # ------------------------------------------------- outputs accumulators
    y1_sum = 0.0
    n_dep = 0
    busy2 = 0.0          # Server 2 busy time inside the window
    n_balk = 0

    # Start rules applied once before the first event at or after t_start.
    start_rules(t_start)

    # ------------------------------------------------------------ event loop
    while True:
        # Next event: departures first (Server 1 then Server 2), then arrivals.
        next_t = math.inf
        next_kind = None
        for k in (0, 1):
            c = servers[k]
            if c is not None and c["depart"] < next_t:
                next_t = c["depart"]
                next_kind = k
        if arr_t < next_t:           # strict: departures win ties
            next_t = arr_t
            next_kind = "arr"
        if next_kind is None or next_t >= t_stop:
            break

        t = next_t
        if next_kind in (0, 1):
            k = next_kind
            c = servers[k]
            servers[k] = None
            events.append((t, "depart", c["id"], k + 1))
            y1_sum += t - c["arr"]
            n_dep += 1
            if k == 1:
                busy2 += t - max(c["start"], t_start)
            start_rules(t)
        else:
            cid = arr_id
            in_system = len(queue) + (servers[0] is not None) + (servers[1] is not None)
            if in_system >= _CAPACITY:
                events.append((t, "balk", cid, None))
                n_balk += 1
            else:
                queue.append({"id": cid, "arr": t})
                events.append((t, "arrive", cid, None))
            # Advance to the next arrival.
            if fixed_arrivals is not None:
                arr_t, arr_id = next_arrival()
            else:
                arr_t, arr_id = next_arrival_sim()
                if arr_t >= t_stop:
                    arr_t, arr_id = math.inf, None
            start_rules(t)

    # Server 2 still serving at t_stop: count its busy time up to t_stop.
    c2 = servers[1]
    if c2 is not None:
        busy2 += t_stop - max(c2["start"], t_start)

    window = t_stop - t_start
    y1 = (y1_sum / n_dep) if n_dep > 0 else float("nan")
    y2 = (busy2 / window) if window > 0 else float("nan")

    result = {"y": (y1, y2), "n_balk": n_balk}
    if record:
        end_queue = [c["arr"] for c in queue]
        end_servers = []
        end_sids = []
        for k in (0, 1):
            c = servers[k]
            if c is None:
                end_servers.append(None)
                end_sids.append(None)
            else:
                end_servers.append({"arr": c["arr"], "elapsed": t_stop - c["start"],
                                    "total": c["total"]})
                end_sids.append(c["id"])
        result["events"] = events
        result["state"] = {
            "queue": end_queue,
            "servers": end_servers,
            "ids": {"queue": [c["id"] for c in queue], "servers": end_sids},
        }
    return result
