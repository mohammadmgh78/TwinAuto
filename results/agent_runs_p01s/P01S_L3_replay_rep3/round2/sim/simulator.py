"""Discrete-event simulator of the two-server help desk.

Implements the System description in CLAUDE.md:
  - two servers, one FCFS queue, at most 8 customers in system (balking otherwise);
  - a server that starts a customer always takes the queue front;
  - Server 1 starts whenever idle and the queue is not empty;
  - Server 2 starts only when idle and >= 3 customers wait; it is
    checked only after a Server 2 completion and immediately after a join;
  - processing order: completions (Server 1 before Server 2) before arrivals at equal times;
  - window [t_start, t_stop).
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

CAPACITY = 8
SERVER2_MIN_WAITING = 3
INF = float("inf")

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _lognorm_cdf(x, mu, sigma):
    if x <= 0:
        return 0.0
    return float(norm.cdf((math.log(x) - mu) / sigma))


def _draw_conditional_total(e, mu, sigma, rng):
    """Draw the full requirement X ~ lognormal(mu, sigma) conditioned on X > e.

    U is uniform on (F(e), 1); X = F^{-1}(U). Returns X (the total requirement).
    """
    F = _lognorm_cdf(e, mu, sigma)
    U = F + (1.0 - F) * rng.random()
    U = min(max(U, 1e-300), 1.0 - 1e-16)
    X = math.exp(mu + sigma * float(norm.ppf(U)))
    return max(X, e)


class _Sim:
    def __init__(self, mu, sigma, rng, fixed_service, t_start, t_stop, record):
        self.mu = mu
        self.sigma = sigma
        self.rng = rng
        self.fixed_service = fixed_service  # list or None
        self.svc_ptr = 0
        self.t_start = t_start
        self.t_stop = t_stop
        self.record = record
        self.events = [] if record else None
        self.queue = deque()  # entries: {'arr', 'id'}
        self.servers = [None, None]  # entries: {'id', 'arr', 'start', 'end', 'total'}
        self.busy2 = 0.0
        self.y1_sum = 0.0
        self.n_dep = 0
        self.n_balk = 0

    def _log(self, t, event, cid, server):
        if self.record:
            self.events.append((t, event, cid, server))

    def _next_service(self):
        if self.fixed_service is not None and self.svc_ptr < len(self.fixed_service):
            v = float(self.fixed_service[self.svc_ptr])
            self.svc_ptr += 1
            return v
        return math.exp(self.mu + self.sigma * float(self.rng.standard_normal()))

    def _start(self, k, t):
        cust = self.queue.popleft()  # both servers take the queue front (FCFS)
        S = self._next_service()
        end = t + S
        self.servers[k] = {"id": cust["id"], "arr": cust["arr"], "start": t,
                           "end": end, "total": S}
        self._log(t, "start", cust["id"], k + 1)
        if k == 1:
            lo = max(t, self.t_start)
            hi = min(end, self.t_stop)
            if hi > lo:
                self.busy2 += hi - lo

    def _s1_rule(self, t):
        if self.servers[0] is None and len(self.queue) > 0:
            self._start(0, t)

    def _s2_rule(self, t):
        if self.servers[1] is None and len(self.queue) >= SERVER2_MIN_WAITING:
            self._start(1, t)

    def _depart(self, k, t):
        srv = self.servers[k]
        self.servers[k] = None
        self._log(t, "depart", srv["id"], k + 1)
        self.y1_sum += t - srv["arr"]
        self.n_dep += 1
        if k == 0:
            self._s1_rule(t)
        else:
            self._s1_rule(t)
            self._s2_rule(t)

    def _arrive(self, t, cid):
        in_service = sum(1 for s in self.servers if s is not None)
        if len(self.queue) + in_service >= CAPACITY:
            self._log(t, "balk", cid, None)
            self.n_balk += 1
            return
        self.queue.append({"arr": t, "id": cid})
        self._log(t, "arrive", cid, None)
        self._s1_rule(t)
        self._s2_rule(t)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    lam = float(p["lambda"][int(period)])
    mu = float(p["mu"])
    sigma = float(p["sigma"])

    t_start = float(t_start)
    t_stop = float(t_stop)
    if t_stop < t_start:
        raise ValueError("t_stop must be >= t_start")
    L = t_stop - t_start
    if fixed is None:
        fixed = {}
    fixed_arr = fixed.get("arrivals")
    fixed_svc = fixed.get("service")

    sim = _Sim(mu, sigma, rng, fixed_svc, t_start, t_stop, record)

    # ---- initial state ----
    ids = state.get("ids") or {}
    q_in = state["queue"]
    q_ids = ids.get("queue")
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(q_in))]
    for a, cid in zip(q_in, q_ids):
        sim.queue.append({"arr": float(a), "id": cid})

    s_in = state["servers"]
    s_ids = ids.get("servers")
    if s_ids is None:
        s_ids = [-100 if s_in[0] is not None else None,
                 -101 if s_in[1] is not None else None]
    for k in (0, 1):
        s = s_in[k]
        if s is None:
            continue
        e = float(s["elapsed"])
        if s.get("total") is not None:
            total = float(s["total"])
        else:
            total = _draw_conditional_total(e, mu, sigma, rng)
        remaining = max(total - e, 0.0)
        start = t_start - e  # service began this long before t_start
        end = t_start + remaining
        sim.servers[k] = {"id": s_ids[k], "arr": float(s["arr"]), "start": start,
                          "end": end, "total": total}
        if k == 1:
            lo = max(start, t_start)
            hi = min(end, t_stop)
            if hi > lo:
                sim.busy2 += hi - lo

    # ---- arrivals ----
    if fixed_arr is not None:
        pairs = sorted(((float(t), i) for i, t in enumerate(fixed_arr)),
                       key=lambda x: (x[0], x[1]))
        arr_list = [(t, i) for t, i in pairs if t_start <= t < t_stop]
    else:
        arr_list = []
        if lam > 0:
            t = t_start
            n = 0
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t_stop:
                    break
                arr_list.append((t, n))
                n += 1
    n_arr = len(arr_list)
    arr_ptr = 0

    # ---- event loop ----
    while True:
        c1 = sim.servers[0]["end"] if sim.servers[0] is not None else INF
        c2 = sim.servers[1]["end"] if sim.servers[1] is not None else INF
        ta = arr_list[arr_ptr][0] if arr_ptr < n_arr else INF
        tc = min(c1, c2)
        if tc == INF and ta == INF:
            break
        if tc <= ta:
            # service completion (completions precede arrivals at equal times)
            if tc >= t_stop:
                break
            if c1 <= c2:
                sim._depart(0, tc)
            else:
                sim._depart(1, tc)
        else:
            if ta >= t_stop:
                break
            cid = arr_list[arr_ptr][1]
            arr_ptr += 1
            sim._arrive(ta, cid)

    y1 = sim.y1_sum / sim.n_dep if sim.n_dep > 0 else float("nan")
    y2 = sim.busy2 / L if L > 0 else float("nan")
    result = {"y": (float(y1), float(y2)), "n_balk": int(sim.n_balk)}

    if record:
        srv_out = []
        srv_ids = []
        for s in sim.servers:
            if s is None:
                srv_out.append(None)
                srv_ids.append(None)
            else:
                srv_out.append({"arr": s["arr"], "elapsed": t_stop - s["start"],
                                "total": s["total"]})
                srv_ids.append(s["id"])
        result["events"] = sim.events
        result["state"] = {
            "queue": [c["arr"] for c in sim.queue],
            "servers": srv_out,
            "ids": {"queue": [c["id"] for c in sim.queue], "servers": srv_ids},
        }
    return result
