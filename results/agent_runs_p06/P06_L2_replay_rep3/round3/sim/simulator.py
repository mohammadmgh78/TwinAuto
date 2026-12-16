"""Discrete-event simulator of the call centre (one 30-minute period, or part of it).

Logic follows the System description, section "Logic". Input models follow
section "Input models". Parameters come from sim/params.json (written by
sim/fit.py) unless a params dict is passed in.
"""

import json
import os
from collections import deque

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

PERIOD_END = 30.0          # minutes; rates change at period boundaries
WAIT_THRESHOLD = 5.0       # Standard priority: w + n/2 >= 5 (w = oldest wait, n = Standard waiting)
NAN = float("nan")
INF = float("inf")
DEFAULT_QUEUE_IDS_BASE = -1
DEFAULT_SERVER_IDS = (-100, -101, -102)


def _draw_lognormal(m, s, rng):
    """Service requirement exp(m + s*Z), Z standard normal from rng."""
    return float(np.exp(m + s * rng.standard_normal()))


def _draw_lognormal_given_exceeds(e, m, s, rng):
    """Total service requirement S ~ lognormal(m, s) conditional on S > e.

    F(e) = Phi((ln e - m)/s) for e > 0, F(0) = 0. The spec draws U uniform on
    (F(e), 1) and sets S = F^-1(U). Here W = 1 - U is uniform on (0, 1 - F(e)],
    and Phi^-1(U) = -Phi^-1(W), which is the same distribution and keeps the tail
    in floating point.
    """
    if e <= 0.0:
        sf = 1.0
    else:
        sf = float(norm.sf((np.log(e) - m) / s))
    w = sf * (1.0 - rng.random())          # uniform on (0, sf]
    z = -float(norm.ppf(w))
    if not np.isfinite(z):
        raise FloatingPointError("conditional lognormal draw underflowed for elapsed=%r" % e)
    return float(np.exp(m + s * z))


class _ArrivalSource:
    """One arrival stream (Premium or Standard) for the period.

    Fixed stream: a sorted list of (time, id) with id None meaning 'number from the
    running counter'. Simulated stream: a Poisson process of the given rate, drawn
    lazily from rng; ids are None (running counter).
    """

    def __init__(self, cls, rng, rate, t_start, items=None):
        self.cls = cls
        self.rng = rng
        self.rate = rate
        self.items = items
        self.ptr = 0
        self.nxt = INF
        if items is None and rate > 0:
            # Poisson process with constant rate in this period, begun at t_start
            # (memorylessness makes this the correct conditional process).
            t = t_start + rng.exponential(1.0 / rate)
            self.nxt = t if t < PERIOD_END else INF

    def peek(self):
        if self.items is not None:
            return self.items[self.ptr][0] if self.ptr < len(self.items) else INF
        return self.nxt

    def pop(self):
        """Return (time, id_or_None) of the next arrival and advance the stream."""
        if self.items is not None:
            t, cid = self.items[self.ptr]
            self.ptr += 1
            return t, cid
        t = self.nxt
        if self.rate > 0:
            t_next = t + self.rng.exponential(1.0 / self.rate)
            self.nxt = t_next if t_next < PERIOD_END else INF
        else:
            self.nxt = INF
        return t, None


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2)}, plus 'events' and 'state' when record=True.

    state: {'queue': [{'arr', 'cls'}, ...], 'servers': [s1, s2, s3], 'ids': ids}
        at time t_start (before any event at t_start). Times are relative to the
        period start.
    period: 0..15.
    fixed: {'arrivals_premium': list|None, 'arrivals_standard': list|None,
            'service': list|None}
    rng: numpy.random.Generator, used for all randomness.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    m = float(params["m"])
    sd = float(params["s"])
    period = int(period)
    rate = {"P": float(params["rate_P"][period]), "S": float(params["rate_S"][period])}

    if fixed is None:
        fixed = {}
    fixed_arr = {"P": fixed.get("arrivals_premium"), "S": fixed.get("arrivals_standard")}
    service_list = fixed.get("service")
    if service_list is not None:
        service_list = [float(x) for x in service_list]

    t_start = float(t_start)
    t_stop = float(t_stop)
    ids_in = state.get("ids") or {}
    ids_queue = ids_in.get("queue")
    ids_servers = ids_in.get("servers")

    # ----- agents -------------------------------------------------------------
    # Each busy agent: dict with cid, cls, arr, e0 (elapsed at t_ref), t_ref,
    # total (full service requirement), dep (absolute departure time).
    ag = [None, None, None]
    for i in range(3):
        s = state["servers"][i]
        if s is None:
            continue
        cid = ids_servers[i] if ids_servers is not None else DEFAULT_SERVER_IDS[i]
        e = float(s["elapsed"])
        if s.get("total") is not None:
            total = float(s["total"])
            remaining = total - e
        else:
            # Still in service: total drawn from lognormal conditional on S > e.
            total = _draw_lognormal_given_exceeds(e, m, sd, rng)
            remaining = total - e
        remaining = max(remaining, 0.0)
        ag[i] = {"cid": cid, "cls": s["cls"], "arr": float(s["arr"]), "e0": e,
                 "t_ref": t_start, "total": total, "dep": t_start + remaining}

    # ----- waiting queue: one deque per type, entries (arr, cid, seq) ---------
    qs = {"P": deque(), "S": deque()}
    seq = 0
    for i, c in enumerate(state["queue"]):
        cid = ids_queue[i] if ids_queue is not None else DEFAULT_QUEUE_IDS_BASE - i
        qs[c["cls"]].append((float(c["arr"]), cid, seq))
        seq += 1
    # Note: seq is only used to restore arrival order across the two lines for
    # the output state; the initial queue is given in arrival order.

    # ----- arrival sources ----------------------------------------------------
    both_fixed = fixed_arr["P"] is not None and fixed_arr["S"] is not None
    items = {"P": None, "S": None}
    if both_fixed:
        # Id = position among all arrivals of the period in time order, Premium
        # before Standard on ties (as in events.csv).
        merged = []
        for cls, order in (("P", 0), ("S", 1)):
            for j, t in enumerate(fixed_arr[cls]):
                merged.append((float(t), order, j, cls))
        merged.sort(key=lambda x: (x[0], x[1], x[2]))
        per_cls = {"P": [], "S": []}
        for idx, (t, _, _, cls) in enumerate(merged):
            per_cls[cls].append((t, idx))
        for cls in ("P", "S"):
            items[cls] = [(t, cid) for (t, cid) in per_cls[cls] if t >= t_start]
    else:
        for cls in ("P", "S"):
            if fixed_arr[cls] is not None:
                # Ids numbered from the running counter (arrivals from t_start on).
                items[cls] = [(float(t), None) for t in sorted(fixed_arr[cls])
                              if float(t) >= t_start]

    src = {cls: _ArrivalSource(cls, rng, rate[cls], t_start, items=items[cls])
           for cls in ("P", "S")}

    # ----- simulation state ---------------------------------------------------
    counter = 0           # running id for arrivals numbered from t_start on
    svc_idx = 0
    waits = {"P": [], "S": []}
    events = [] if record else None

    def draw_service():
        nonlocal svc_idx
        if service_list is not None and svc_idx < len(service_list):
            total = service_list[svc_idx]
            svc_idx += 1
            return total
        return _draw_lognormal(m, sd, rng)

    def start_service(a, cid, cls, arr, t):
        total = draw_service()
        ag[a] = {"cid": cid, "cls": cls, "arr": arr, "e0": 0.0, "t_ref": t,
                 "total": total, "dep": t + total}
        waits[cls].append(t - arr)
        if record:
            events.append((t, "start", cid, a + 1, cls))

    def depart(a, t):
        c = ag[a]
        ag[a] = None
        if record:
            events.append((t, "depart", c["cid"], a + 1, c["cls"]))
        # Selection rule, applied only when an agent becomes free.
        # Rule 1: n = Standard customers waiting, w = wait of the oldest one.
        # Take the oldest Standard customer if w + n/2 >= 5.
        if qs["S"] and (t - qs["S"][0][0]) + len(qs["S"]) / 2.0 >= WAIT_THRESHOLD:
            cls = "S"
        elif qs["P"]:
            cls = "P"
        elif qs["S"]:
            cls = "S"
        else:
            return  # agent becomes idle
        arr, cid, _ = qs[cls].popleft()
        start_service(a, cid, cls, arr, t)

    def arrive(cls, t, cid):
        nonlocal seq
        if record:
            events.append((t, "arrive", cid, None, cls))
        # Arrival rule: lowest-numbered idle agent, else join the line.
        for a in range(3):
            if ag[a] is None:
                start_service(a, cid, cls, t, t)
                return
        qs[cls].append((t, cid, seq))
        seq += 1

    # ----- event loop ---------------------------------------------------------
    while True:
        t_dep = INF
        dep_agent = None
        for a in range(3):
            if ag[a] is not None and ag[a]["dep"] < t_dep:
                t_dep = ag[a]["dep"]
        t_p = src["P"].peek()
        t_s = src["S"].peek()
        t_next = min(t_dep, t_p, t_s)
        if t_next == INF or t_next >= t_stop:
            break
        if t_dep == t_next:
            # Departures first, in agent-number order.
            for a in range(3):
                if ag[a] is not None and ag[a]["dep"] == t_next:
                    dep_agent = a
                    break
            depart(dep_agent, t_next)
        else:
            # Arrivals next; Premium before Standard on a tie.
            cls = "P" if t_p <= t_s else "S"
            t, cid = src[cls].pop()
            if cid is None:
                cid = counter
                counter += 1
            arrive(cls, t, cid)

    # ----- outputs ------------------------------------------------------------
    y1 = float(np.mean(waits["P"])) if waits["P"] else NAN
    y2 = float(np.mean(waits["S"])) if waits["S"] else NAN
    result = {"y": (y1, y2)}

    if record:
        # State at t_stop, queue in order of arrival, elapsed up to t_stop.
        q_all = []
        for cls in ("P", "S"):
            for arr, cid, sq in qs[cls]:
                q_all.append((sq, arr, cid, cls))
        q_all.sort(key=lambda x: x[0])
        servers_out = []
        ids_srv_out = []
        for a in range(3):
            c = ag[a]
            if c is None:
                servers_out.append(None)
                ids_srv_out.append(None)
            else:
                servers_out.append({
                    "arr": c["arr"], "cls": c["cls"],
                    "elapsed": c["e0"] + (t_stop - c["t_ref"]),
                    "total": c["total"],
                })
                ids_srv_out.append(c["cid"])
        result["events"] = events
        result["state"] = {
            "queue": [{"arr": arr, "cls": cls} for (_, arr, _, cls) in q_all],
            "servers": servers_out,
            "ids": {"queue": [cid for (_, _, cid, _) in q_all],
                    "servers": ids_srv_out},
        }

    return result
