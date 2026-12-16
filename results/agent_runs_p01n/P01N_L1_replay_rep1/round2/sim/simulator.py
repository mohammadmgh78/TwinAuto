"""Discrete-event simulator of the help desk (two servers, one queue, capacity 8).

Built from the System description in CLAUDE.md. Logic:

* Capacity 8 in system (queue + service, both servers). An arrival with N = 8
  in system balks (counted in n_balk, never joins).
* FCFS queue. Server 1 starts the front customer whenever it is idle and the
  queue is non-empty. Server 2 starts the front customer only if idle and at
  least 3 customers are waiting. Non-preemptive service.
* Start rules are applied at the start of the window and after every event,
  Server 1 first, then Server 2.
* Event order at equal times: departures (Server 1 before Server 2), then
  arrivals in arrival order.
"""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

CAPACITY = 8
SERVER2_MIN_WAITING = 3
INF = float("inf")


def _draw_lognormal(rng, mu, sigma):
    """Ordinary draw S = exp(mu + sigma Z)."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_remaining(rng, elapsed, mu, sigma):
    """Requirement S drawn from the lognormal conditioned on S > elapsed.

    U is uniform on (F(e), 1). Writing W = 1 - U, W is uniform on (0, 1 - F(e)]
    = (0, sf(z_e)], which gives the same distribution as U, and Z = Phi^-1(U)
    = -Phi^-1(W) is computed from the survival form to avoid rounding when F(e)
    is close to 1. Returns the total requirement S (not the remaining time).
    """
    if elapsed <= 0.0:
        return _draw_lognormal(rng, mu, sigma)
    z_e = (math.log(elapsed) - mu) / sigma
    sf = float(norm.sf(z_e))              # 1 - F(e)
    w = (1.0 - rng.random()) * sf         # in (0, sf]
    z = float(norm.isf(w))                # Phi^-1(1 - w) = Phi^-1(U)
    return math.exp(mu + sigma * z)


class _Simulator:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop, record):
        self.rng = rng
        self.mu = float(params["mu"])
        self.sigma = float(params["sigma"])
        self.lam = float(params["lambda"][period])  # arrivals per minute
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)
        self.record = record

        fixed = fixed or {}
        self.fixed_service = (list(fixed["service"])
                              if fixed.get("service") is not None else None)
        self.svc_idx = 0

        self.events = []
        self.sojourns = []       # time in system of customers departing in window
        self.busy2 = 0.0         # Server 2 busy time within window
        self.n_balk = 0

        ids = state.get("ids") or {}
        q_times = [float(a) for a in state["queue"]]
        q_ids = ids.get("queue")
        if q_ids is None:
            q_ids = [-(i + 1) for i in range(len(q_times))]
        self.queue = deque((a, int(c)) for a, c in zip(q_times, q_ids))

        s_ids = ids.get("servers")
        if s_ids is None:
            s_ids = [-100, -101]

        # Arrivals of the window
        self.arr_times, self.arr_ids = self._arrival_list(fixed.get("arrivals"))
        self.ai = 0

        # Servers: dict with arr, cid, e0 (elapsed at t0), t0, total, dep
        self.srv = [None, None, None]  # index 1 and 2 used
        for k in (1, 2):
            s = state["servers"][k - 1]
            if s is None:
                continue
            e = float(s["elapsed"])
            total = s.get("total")
            if total is None:
                total = _draw_remaining(self.rng, e, self.mu, self.sigma)
            else:
                total = float(total)
            remaining = max(0.0, total - e)
            cid = s_ids[k - 1]
            self.srv[k] = {
                "arr": float(s["arr"]),
                "cid": None if cid is None else int(cid),
                "e0": e,
                "t0": self.t_start,
                "total": total,
                "dep": self.t_start + remaining,
            }

    # ------------------------------------------------------------------
    def _arrival_list(self, fixed_arrivals):
        if fixed_arrivals is not None:
            pairs = [(float(t), i) for i, t in enumerate(fixed_arrivals)
                     if self.t_start <= float(t) < self.t_stop]
            pairs.sort(key=lambda p: (p[0], p[1]))
            return [p[0] for p in pairs], [p[1] for p in pairs]
        times = []
        if self.lam > 0.0:
            t = self.t_start
            while True:
                t += self.rng.exponential(1.0 / self.lam)
                if t >= self.t_stop:
                    break
                times.append(t)
        return times, list(range(len(times)))

    def _draw_service(self):
        if self.fixed_service is not None and self.svc_idx < len(self.fixed_service):
            v = float(self.fixed_service[self.svc_idx])
            self.svc_idx += 1
            return v
        return _draw_lognormal(self.rng, self.mu, self.sigma)

    def _log(self, t, event, cid, server):
        if self.record:
            self.events.append((float(t), event, cid, server))

    def _start(self, k, t):
        arr, cid = self.queue.popleft()
        total = self._draw_service()
        self.srv[k] = {
            "arr": arr,
            "cid": cid,
            "e0": 0.0,
            "t0": t,
            "total": total,
            "dep": t + total,
        }
        self._log(t, "start", cid, k)

    def _apply_start_rules(self, t):
        # Server 1 first
        if self.srv[1] is None and self.queue:
            self._start(1, t)
        # Server 2 test uses the queue length after any Server 1 start
        if self.srv[2] is None and len(self.queue) >= SERVER2_MIN_WAITING:
            self._start(2, t)

    def _depart(self, k, t):
        s = self.srv[k]
        self.srv[k] = None
        self._log(t, "depart", s["cid"], k)
        if self.t_start <= t < self.t_stop:
            self.sojourns.append(t - s["arr"])
        if k == 2:
            self.busy2 += t - s["t0"]

    def _arrive(self, t):
        cid = self.arr_ids[self.ai]
        self.ai += 1
        n = len(self.queue) + (self.srv[1] is not None) + (self.srv[2] is not None)
        if n < CAPACITY:
            self.queue.append((t, cid))
            self._log(t, "arrive", cid, None)
        else:
            self.n_balk += 1
            self._log(t, "balk", cid, None)

    # ------------------------------------------------------------------
    def run(self):
        self._apply_start_rules(self.t_start)
        while True:
            d1 = self.srv[1]["dep"] if self.srv[1] is not None else INF
            d2 = self.srv[2]["dep"] if self.srv[2] is not None else INF
            ta = self.arr_times[self.ai] if self.ai < len(self.arr_times) else INF
            t = min(d1, d2, ta)
            if t >= self.t_stop:
                break
            if d1 == t:
                self._depart(1, t)
            elif d2 == t:
                self._depart(2, t)
            else:
                self._arrive(t)
            self._apply_start_rules(t)

        # Server 2 still busy at t_stop: count busy time up to t_stop
        if self.srv[2] is not None:
            self.busy2 += self.t_stop - self.srv[2]["t0"]

    def outputs(self):
        if self.sojourns:
            y1 = float(np.mean(self.sojourns))
        else:
            y1 = float("nan")
        length = self.t_stop - self.t_start
        y2 = self.busy2 / length if length > 0 else float("nan")
        return y1, y2

    def end_state(self):
        servers = []
        s_ids = []
        for k in (1, 2):
            s = self.srv[k]
            if s is None:
                servers.append(None)
                s_ids.append(None)
            else:
                servers.append({
                    "arr": s["arr"],
                    "elapsed": s["e0"] + (self.t_stop - s["t0"]),
                    "total": s["total"],
                })
                s_ids.append(s["cid"])
        return {
            "queue": [a for a, _ in self.queue],
            "servers": servers,
            "ids": {"queue": [c for _, c in self.queue], "servers": s_ids},
        }


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.

    See CLAUDE.md, *Interface*, for the meaning of every argument.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    sim = _Simulator(state, int(period), fixed, rng, params,
                     t_start, t_stop, record)
    sim.run()
    y1, y2 = sim.outputs()
    out = {"y": (y1, y2), "n_balk": int(sim.n_balk)}
    if record:
        out["events"] = sim.events
        out["state"] = sim.end_state()
    return out
