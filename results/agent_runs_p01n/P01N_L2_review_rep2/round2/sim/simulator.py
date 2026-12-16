"""Discrete-event simulator of the help desk (two servers, one FCFS queue, capacity 8).

Logic follows the System description in CLAUDE.md exactly:
  - balking when 8 customers are in the system;
  - dispatch rule: Server 1 takes the queue front when idle; Server 2 takes it only
    when idle and at least 3 customers are waiting (counted after step 1);
  - non-preemptive service; service requirement drawn at service start;
  - event order at equal times: departures (Server 1 before Server 2, each followed by
    dispatch), then arrivals in arrival order.
"""

import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

MAX_IN_SYSTEM = 8          # customers in queue + in service, balk at this level
SERVER2_MIN_QUEUE = 3      # Server 2 starts only if at least this many are waiting
                           # (counted after step 1, front customer included)

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load_default_params():
    with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as fh:
        return json.load(fh)


# Loaded once at import, as required.
_DEFAULT_PARAMS = _load_default_params()


def _lognormal_cdf(x, m, s):
    """F(x) for the lognormal with ln-mean m and ln-std s; F(0) = 0."""
    if x <= 0.0:
        return 0.0
    return float(ndtr((math.log(x) - m) / s))


def _lognormal_total_given_exceeds(rng, m, s, e):
    """Draw T from the lognormal conditional on T > e: U ~ Uniform(F(e), 1), T = F^-1(U)."""
    F_e = _lognormal_cdf(e, m, s)
    U = F_e + (1.0 - F_e) * float(rng.random())
    return math.exp(m + s * float(ndtri(U)))


class _HelpDesk:
    def __init__(self, m, s, rng, service_list, record):
        self.m = m
        self.s = s
        self.rng = rng
        self.service_list = service_list   # None or list
        self.service_pos = 0
        self.record = record
        self.queue = []                    # list of [customer_id, arrival_time]
        self.srv = [None, None]            # dicts: id, arr, start, total, depart
        self.events = []
        self.y1_sum = 0.0
        self.y1_n = 0
        self.n_balk = 0
        self.s2_busy = 0.0
        self.s2_since = None

    # ---- helpers -------------------------------------------------------
    def _rec(self, t, event, cid, server):
        if self.record:
            self.events.append((t, event, cid, server))

    def _draw_service(self):
        if self.service_list is not None and self.service_pos < len(self.service_list):
            x = float(self.service_list[self.service_pos])
            self.service_pos += 1
            return x
        return math.exp(self.m + self.s * float(self.rng.standard_normal()))

    def _busy_count(self):
        return sum(1 for s in self.srv if s is not None)

    # ---- dispatch and events ------------------------------------------
    def _start(self, k, cust, t):
        total = self._draw_service()
        self.srv[k] = {"id": cust[0], "arr": cust[1], "start": t,
                       "total": total, "depart": t + total}
        if k == 1:
            self.s2_since = t
        self._rec(t, "start", cust[0], k + 1)

    def _dispatch(self, t):
        # step 1: Server 1
        if self.srv[0] is None and self.queue:
            self._start(0, self.queue.pop(0), t)
        # step 2: Server 2, counted after step 1
        if self.srv[1] is None and len(self.queue) >= SERVER2_MIN_QUEUE:
            self._start(1, self.queue.pop(0), t)

    def _depart(self, k, t):
        c = self.srv[k]
        self.srv[k] = None
        self._rec(t, "depart", c["id"], k + 1)
        self.y1_sum += t - c["arr"]
        self.y1_n += 1
        if k == 1:
            self.s2_busy += t - self.s2_since
            self.s2_since = None
        self._dispatch(t)

    def _arrive(self, cid, t):
        if len(self.queue) + self._busy_count() >= MAX_IN_SYSTEM:
            self.n_balk += 1
            self._rec(t, "balk", cid, None)
        else:
            self.queue.append([cid, t])
            self._rec(t, "arrive", cid, None)
            self._dispatch(t)

    def run(self, arrivals, t_stop):
        """arrivals: sorted list of (time, customer_id) within [t_start, t_stop)."""
        ai = 0
        n_arr = len(arrivals)
        while True:
            t_dep = math.inf
            for s in self.srv:
                if s is not None and s["depart"] < t_dep:
                    t_dep = s["depart"]
            t_arr = arrivals[ai][0] if ai < n_arr else math.inf
            t = min(t_dep, t_arr)
            if t == math.inf or t >= t_stop:
                break
            # 1. departures at time t, Server 1 before Server 2, each followed by dispatch
            for k in (0, 1):
                s = self.srv[k]
                if s is not None and s["depart"] == t:
                    self._depart(k, t)
            # 2. arrivals at time t, in arrival order
            while ai < n_arr and arrivals[ai][0] == t:
                self._arrive(arrivals[ai][1], t)
                ai += 1
            # Any departure created at t by a zero service time is picked up in the
            # next iteration, since t is recomputed from the current state.

    def state_at(self, t_stop):
        servers, srv_ids = [], []
        for s in self.srv:
            if s is None:
                servers.append(None)
                srv_ids.append(None)
            else:
                servers.append({"arr": s["arr"], "elapsed": t_stop - s["start"],
                                "total": s["total"]})
                srv_ids.append(s["id"])
        return {
            "queue": [c[1] for c in self.queue],
            "servers": servers,
            "ids": {"queue": [c[0] for c in self.queue], "servers": srv_ids},
        }


def _poisson_arrivals(rng, lam, t_start, t_stop):
    """Arrival times of a homogeneous Poisson process of rate lam in [t_start, t_stop)."""
    times = []
    if lam <= 0:
        return times
    t = t_start
    while True:
        t += float(rng.exponential(1.0 / lam))
        if t >= t_stop:
            break
        times.append(t)
    return times


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    m = float(p["service"]["m"])
    sigma = float(p["service"]["s"])
    lam = float(p["arrivals"]["lambda"][int(period)])
    fixed = fixed or {}
    arr_fixed = fixed.get("arrivals")
    svc_fixed = fixed.get("service")
    service_list = None if svc_fixed is None else [float(x) for x in svc_fixed]

    t_start = float(t_start)
    t_stop = float(t_stop)
    sim = _HelpDesk(m, sigma, rng, service_list, record)

    # ---- starting state -----------------------------------------------
    ids = state.get("ids") or {}
    q_ids = ids.get("queue")
    s_ids = ids.get("servers")
    for k, a in enumerate(state.get("queue", [])):
        cid = q_ids[k] if q_ids is not None else -(k + 1)
        sim.queue.append([cid, float(a)])

    for k in range(2):
        s = state["servers"][k]
        if s is None:
            continue
        cid = s_ids[k] if s_ids is not None else (-100 if k == 0 else -101)
        e = float(s["elapsed"])
        arr = float(s["arr"])
        T = s.get("total")
        if T is not None:
            T = float(T)
        else:
            T = _lognormal_total_given_exceeds(rng, m, sigma, e)
        depart = t_start + (T - e)
        sim.srv[k] = {"id": cid, "arr": arr, "start": t_start - e,
                      "total": T, "depart": depart}
    if sim.srv[1] is not None:
        sim.s2_since = t_start

    # ---- arrivals -------------------------------------------------------
    if arr_fixed is not None:
        arrivals = [(float(t), i) for i, t in enumerate(arr_fixed)
                    if t_start <= float(t) < t_stop]
    else:
        ts = _poisson_arrivals(rng, lam, t_start, t_stop)
        arrivals = [(t, i) for i, t in enumerate(ts)]
    arrivals.sort(key=lambda x: (x[0], x[1]))

    # Dispatch rule applied once to the starting state, before events at t_start.
    sim._dispatch(t_start)

    sim.run(arrivals, t_stop)

    # Server 2 busy time up to t_stop.
    if sim.srv[1] is not None:
        sim.s2_busy += t_stop - sim.s2_since
        sim.s2_since = t_stop

    window = t_stop - t_start
    y1 = sim.y1_sum / sim.y1_n if sim.y1_n > 0 else float("nan")
    y2 = sim.s2_busy / window if window > 0 else float("nan")
    out = {"y": (y1, y2), "n_balk": sim.n_balk}
    if record:
        out["events"] = sim.events
        out["state"] = sim.state_at(t_stop)
    return out
