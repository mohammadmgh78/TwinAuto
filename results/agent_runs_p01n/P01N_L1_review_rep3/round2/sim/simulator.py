"""Discrete-event simulator of the two-server help desk (CLAUDE.md, System description).

Entry point: simulate_period(state, period, fixed, rng, params=None, t_start=0.0,
t_stop=30.0, record=False).
"""

import json
import math
import os
from collections import deque

from scipy.stats import norm

CAPACITY = 8              # max customers in system (queue + both servers)
OVERFLOW_QUEUE_MIN = 3    # Server 2 starts a customer only if >= this many are waiting
PERIOD_LEN = 30.0         # minutes per period

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _fh:
    _DEFAULT_PARAMS = json.load(_fh)


def _draw_service(rng, mu, sigma):
    """Ordinary lognormal service requirement."""
    return math.exp(mu + sigma * rng.standard_normal())


def _draw_service_above(rng, mu, sigma, e):
    """Full requirement S ~ lognormal conditioned on S > e, by inverse CDF on the upper tail."""
    if e <= 0.0:
        return _draw_service(rng, mu, sigma)
    z_e = (math.log(e) - mu) / sigma
    tail = norm.sf(z_e)                 # P(Z > z_e)
    v = 1.0 - rng.random()              # uniform on (0, 1]
    z = norm.isf(tail * v)              # Z | Z > z_e
    return math.exp(mu + sigma * z)


class _Sim:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop):
        self.rng = rng
        self.mu = float(params["service_mu"])
        self.sigma = float(params["service_sigma"])
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)

        self.events = []        # (time, event, customer, server)
        self.n_balk = 0
        self.sojourns = []      # time in system of departures in the window
        self.busy2 = 0.0        # accumulated Server 2 busy time in the window
        self.busy2_from = None  # start of current Server 2 service interval (inside window)

        fixed = fixed or {}
        fixed_service = fixed.get("service")
        self.fixed_service = list(fixed_service) if fixed_service is not None else []
        self.svc_pos = 0

        # ---- initial state -------------------------------------------------
        ids = state.get("ids") or {}
        q_arr = list(state.get("queue") or [])
        q_ids = ids.get("queue")
        if q_ids is None:
            q_ids = [-(k + 1) for k in range(len(q_arr))]
        self.queue = deque((float(a), int(c)) for a, c in zip(q_arr, q_ids))

        s_ids = ids.get("servers")
        default_server_ids = (-100, -101)
        self.srv = [None, None, None]  # index 1 and 2 used
        s_list = state.get("servers") or [None, None]
        for sidx in (1, 2):
            s = s_list[sidx - 1]
            if s is None:
                continue
            cid = None if s_ids is None else s_ids[sidx - 1]
            if cid is None:
                cid = default_server_ids[sidx - 1]
            e = float(s["elapsed"])
            total = s.get("total")
            if total is None:
                total = _draw_service_above(self.rng, self.mu, self.sigma, e)
            total = float(total)
            remaining = total - e
            if remaining < 0.0:
                # Guard only: a service cannot have received more than its requirement.
                remaining = 0.0
            self.srv[sidx] = {
                "cid": int(cid),
                "arr": float(s["arr"]),
                "start": self.t_start - e,
                "dep": self.t_start + remaining,
                "total": total,
            }
            if sidx == 2:
                self.busy2_from = self.t_start

        # ---- arrivals (time, customer id), in processing order ---------------
        arr_list = fixed.get("arrivals")
        if arr_list is not None:
            pairs = [(float(a), i) for i, a in enumerate(arr_list) if float(a) >= self.t_start]
            pairs.sort(key=lambda p: (p[0], p[1]))
        else:
            rate = float(params["arrival_rates"][period])  # per minute
            pairs = []
            if rate > 0.0:
                t = self.t_start
                k = 0
                while True:
                    t += rng.exponential(1.0 / rate)
                    if t >= PERIOD_LEN:
                        break
                    pairs.append((t, k))
                    k += 1
        self.arrivals = pairs
        self.arr_pos = 0

    # ---- dispatch rules ----------------------------------------------------
    def _start(self, sidx, t):
        arr, cid = self.queue.popleft()
        if self.svc_pos < len(self.fixed_service):
            total = float(self.fixed_service[self.svc_pos])
            self.svc_pos += 1
        else:
            total = _draw_service(self.rng, self.mu, self.sigma)
        self.srv[sidx] = {"cid": cid, "arr": arr, "start": t, "dep": t + total, "total": total}
        self.events.append((t, "start", cid, sidx))
        if sidx == 2:
            self.busy2_from = t

    def _dispatch(self, t):
        # Server 1 rule first, then Server 2 rule (sees the queue after Server 1's take).
        if self.srv[1] is None and len(self.queue) >= 1:
            self._start(1, t)
        if self.srv[2] is None and len(self.queue) >= OVERFLOW_QUEUE_MIN:
            self._start(2, t)

    # ---- event handlers -----------------------------------------------------
    def _depart(self, sidx, t):
        s = self.srv[sidx]
        self.srv[sidx] = None
        self.sojourns.append(t - s["arr"])
        if sidx == 2:
            self.busy2 += t - self.busy2_from
            self.busy2_from = None
        self.events.append((t, "depart", s["cid"], sidx))

    def _arrive(self, t, cid):
        in_system = len(self.queue) + sum(1 for s in (self.srv[1], self.srv[2]) if s is not None)
        if in_system < CAPACITY:
            self.queue.append((t, cid))
            self.events.append((t, "arrive", cid, None))
        else:
            self.n_balk += 1
            self.events.append((t, "balk", cid, None))

    # ---- main loop -----------------------------------------------------------
    def run(self):
        self._dispatch(self.t_start)  # initial state: apply dispatch rules once
        while True:
            # Candidate next events: (time, rank, seq, action, server).
            # Rank: departure S1 = 0, departure S2 = 1, arrival = 2 (departures first).
            best = None
            for sidx in (1, 2):
                s = self.srv[sidx]
                if s is not None:
                    c = (s["dep"], sidx - 1, 0, "dep", sidx)
                    if best is None or c[:3] < best[:3]:
                        best = c
            if self.arr_pos < len(self.arrivals):
                t_arr, _ = self.arrivals[self.arr_pos]
                c = (t_arr, 2, self.arr_pos, "arr", None)
                if best is None or c[:3] < best[:3]:
                    best = c
            if best is None or best[0] >= self.t_stop:
                break
            t = best[0]
            if best[3] == "dep":
                self._depart(best[4], t)
            else:
                _, cid = self.arrivals[self.arr_pos]
                self.arr_pos += 1
                self._arrive(t, cid)
            self._dispatch(t)

        # Server 2 service still in progress at t_stop counts up to t_stop.
        if self.srv[2] is not None:
            self.busy2 += self.t_stop - self.busy2_from
        return self

    def outputs(self):
        y1 = sum(self.sojourns) / len(self.sojourns) if self.sojourns else float("nan")
        window = self.t_stop - self.t_start
        y2 = self.busy2 / window if window > 0 else float("nan")
        return y1, y2

    def final_state(self):
        queue = [a for a, _ in self.queue]
        q_ids = [c for _, c in self.queue]
        servers, s_ids = [], []
        for sidx in (1, 2):
            s = self.srv[sidx]
            if s is None:
                servers.append(None)
                s_ids.append(None)
            else:
                servers.append({
                    "arr": s["arr"],
                    "elapsed": self.t_stop - s["start"],
                    "total": s["total"],
                })
                s_ids.append(s["cid"])
        return {"queue": queue, "servers": servers, "ids": {"queue": q_ids, "servers": s_ids}}


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    period = int(period)
    if not 0 <= period < 16:
        raise ValueError(f"period must be 0..15, got {period}")
    sim = _Sim(state, period, fixed, rng, params, t_start, t_stop).run()
    y1, y2 = sim.outputs()
    out = {"y": (y1, y2), "n_balk": int(sim.n_balk)}
    if record:
        out["events"] = sim.events
        out["state"] = sim.final_state()
    return out
