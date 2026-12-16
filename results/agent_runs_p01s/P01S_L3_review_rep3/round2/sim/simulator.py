"""Discrete-event simulator of the two-server help desk (see CLAUDE.md, System description)."""
import json
import math
import os
from collections import deque

import numpy as np
from scipy.stats import norm

CAPACITY = 8               # max customers in system (waiting + in service)
OVERFLOW_THRESHOLD = 3     # Server 2 starts only if at least this many are waiting
PERIOD_MINUTES = 30.0

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _draw_total_given_elapsed(rng, mu, sigma, elapsed):
    """Lognormal total requirement conditioned on being > elapsed.

    U ~ Uniform(F(elapsed), 1), total = F^{-1}(U), where F is the lognormal cdf.
    Since F(x) = Phi((ln x - mu)/sigma), this is computed on the normal scale.
    """
    if elapsed > 0.0:
        lower = float(norm.cdf((math.log(elapsed) - mu) / sigma))
    else:
        lower = 0.0
    u = float(rng.uniform(lower, 1.0))
    u = min(max(u, 1e-300), 1.0 - 1e-16)  # guard the open endpoints of ppf
    total = math.exp(mu + sigma * float(norm.ppf(u)))
    return max(total, elapsed)


class _Sim:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop, record):
        self.rng = rng
        self.params = params
        self.mu = float(params["service"]["mu"])
        self.sigma = float(params["service"]["sigma"])
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)
        self.record = record
        self.events = [] if record else None

        fixed = fixed or {}
        self.fixed_service = fixed.get("service")
        self.svc_idx = 0

        # Customers: queue holds (arr, id); servers hold dicts or None.
        ids = state.get("ids")
        q_times = [float(a) for a in state["queue"]]
        if ids is not None and ids.get("queue") is not None:
            q_ids = list(ids["queue"])
        else:
            q_ids = [-(i + 1) for i in range(len(q_times))]
        self.queue = deque(zip(q_times, q_ids))

        srv_ids_given = ids.get("servers") if ids is not None else None
        default_srv_ids = [-100, -101]
        self.servers = [None, None]
        self.s2_spans = []  # (start, total) of every service started on Server 2
        for k in (0, 1):
            s = state["servers"][k]
            if s is None:
                continue
            if srv_ids_given is not None and srv_ids_given[k] is not None:
                cid = srv_ids_given[k]
            else:
                cid = default_srv_ids[k]
            elapsed = float(s["elapsed"])
            total = s.get("total")
            if total is None:
                total = _draw_total_given_elapsed(rng, self.mu, self.sigma, elapsed)
            else:
                total = float(total)
            start = self.t_start - elapsed
            self.servers[k] = {
                "arr": float(s["arr"]),
                "id": cid,
                "start": start,
                "total": total,
                "dep": max(start + total, self.t_start),
            }
            if k == 1:
                self.s2_spans.append((start, total))

        # Arrivals of the window, as (time, id), sorted by time.
        if fixed.get("arrivals") is not None:
            arrivals = [
                (float(a), i)
                for i, a in enumerate(fixed["arrivals"])
                if self.t_start <= float(a) < self.t_stop
            ]
            arrivals.sort(key=lambda x: x[0])
        else:
            arrivals = []
            lam = float(params["arrival_rate"][period])
            end = min(self.t_stop, PERIOD_MINUTES)
            if lam > 0.0:
                t = self.t_start
                k_id = 0
                while True:
                    t += float(rng.exponential(1.0 / lam))
                    if t >= end:
                        break
                    arrivals.append((t, k_id))
                    k_id += 1
        self.arrivals = arrivals
        self.ai = 0

        self.depart_sojourn = []
        self.n_balk = 0

    # ----- helpers -----
    def _log(self, t, ev, cid, srv):
        if self.record:
            self.events.append((t, ev, cid, srv))

    def _draw_service(self):
        if self.fixed_service is not None and self.svc_idx < len(self.fixed_service):
            s = float(self.fixed_service[self.svc_idx])
            self.svc_idx += 1
            return s
        return math.exp(self.mu + self.sigma * float(self.rng.standard_normal()))

    def _start(self, k, entry, t):
        arr, cid = entry
        total = self._draw_service()
        self.servers[k] = {
            "arr": arr,
            "id": cid,
            "start": t,
            "total": total,
            "dep": t + total,
        }
        self._log(t, "start", cid, k + 1)
        if k == 1:
            self.s2_spans.append((t, total))

    def _server1_rule(self, t):
        if self.servers[0] is None and self.queue:
            self._start(0, self.queue.popleft(), t)

    def _server2_rule(self, t):
        if self.servers[1] is None and len(self.queue) >= OVERFLOW_THRESHOLD:
            self._start(1, self.queue.popleft(), t)

    # ----- event handlers -----
    def _completion(self, k, t):
        s = self.servers[k]
        self.servers[k] = None
        self._log(t, "depart", s["id"], k + 1)
        self.depart_sojourn.append(t - s["arr"])
        if k == 0:
            self._server1_rule(t)
        else:
            self._server2_rule(t)

    def _arrival(self, t, cid):
        n_in = len(self.queue) + sum(1 for s in self.servers if s is not None)
        if n_in >= CAPACITY:
            self._log(t, "balk", cid, None)
            self.n_balk += 1
            return
        self.queue.append((t, cid))
        self._log(t, "arrive", cid, None)
        self._server1_rule(t)
        self._server2_rule(t)

    # ----- main loop -----
    def run(self):
        inf = math.inf
        while True:
            tc, kc = inf, None
            for k in (0, 1):  # Server 1 first on ties
                s = self.servers[k]
                if s is not None and s["dep"] < tc:
                    tc, kc = s["dep"], k
            ta = self.arrivals[self.ai][0] if self.ai < len(self.arrivals) else inf

            if kc is not None and tc <= ta:
                if tc >= self.t_stop:
                    break
                self._completion(kc, tc)
            elif self.ai < len(self.arrivals):
                if ta >= self.t_stop:
                    break
                t, cid = self.arrivals[self.ai]
                self.ai += 1
                self._arrival(t, cid)
            else:
                break

    def outputs(self):
        if self.depart_sojourn:
            y1 = float(np.mean(self.depart_sojourn))
        else:
            y1 = float("nan")
        window = self.t_stop - self.t_start
        if window > 0:
            busy = 0.0
            for st, tot in self.s2_spans:
                busy += max(0.0, min(st + tot, self.t_stop) - max(st, self.t_start))
            y2 = busy / window
        else:
            y2 = float("nan")
        return y1, y2

    def final_state(self):
        queue = [a for a, _ in self.queue]
        q_ids = [c for _, c in self.queue]
        servers = []
        srv_ids = []
        for s in self.servers:
            if s is None:
                servers.append(None)
                srv_ids.append(None)
            else:
                servers.append({
                    "arr": s["arr"],
                    "elapsed": self.t_stop - s["start"],
                    "total": s["total"],
                })
                srv_ids.append(s["id"])
        return {"queue": queue, "servers": servers,
                "ids": {"queue": q_ids, "servers": srv_ids}}


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    sim = _Sim(state, period, fixed, rng, params, t_start, t_stop, record)
    sim.run()
    y1, y2 = sim.outputs()
    out = {"y": (y1, y2), "n_balk": int(sim.n_balk)}
    if record:
        out["events"] = list(sim.events)
        out["state"] = sim.final_state()
    return out
