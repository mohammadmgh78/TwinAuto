"""Discrete-event simulator of the help desk (System description in CLAUDE.md).

Times are in minutes from the period start. Agents 1 and 2 always answer;
Agent 3 is on the phones only while serving a call (None = back office).
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

_NAN = float("nan")
_U_MIN = 1e-300
_U_MAX = 1.0 - 2.0 ** -53


def _lognormal_cdf(e, mu, sigma):
    if e <= 0.0:
        return 0.0
    return float(ndtr((math.log(e) - mu) / sigma))


def _draw_total_given_elapsed(e, mu, sigma, rng):
    """Total requirement S drawn from the lognormal conditioned on S > e.

    u ~ Uniform(F(e), 1), S = F^-1(u). Returned value is at least e.
    """
    f = _lognormal_cdf(e, mu, sigma)
    u = float(rng.uniform(f, 1.0))
    u = min(max(u, _U_MIN), _U_MAX)
    s = math.exp(mu + sigma * float(ndtri(u)))
    return max(s, float(e))


class _PeriodSim:
    def __init__(self, queue, servers, arrivals, mu, sigma, rng, fixed_srv,
                 t_start, t_stop, record):
        self.queue = queue            # list of {'arr', 'id'}, earliest first
        self.servers = servers        # 3 entries: None or {'id','arr','start','total','end'}
        self.arrivals = arrivals      # list of (time, id), sorted by time, all >= t_start
        self.mu = mu
        self.sigma = sigma
        self.rng = rng
        self.fixed_srv = fixed_srv    # dict agent -> list, or None
        self.ptr = {1: 0, 2: 0, 3: 0}
        self.t_start = t_start
        self.t_stop = t_stop
        self.record = record
        self.events = []
        self.starts = []              # (wait, agent) for calls starting in the window
        self.integral = 0.0           # integral of queue length over the window
        self.last = t_start

    # ---- helpers -------------------------------------------------------
    def _service_time(self, agent):
        if self.fixed_srv is not None:
            lst = self.fixed_srv.get(str(agent))
            if lst is not None and self.ptr[agent] < len(lst):
                s = float(lst[self.ptr[agent]])
                self.ptr[agent] += 1
                return s
        return math.exp(self.mu + self.sigma * float(self.rng.standard_normal()))

    def _integrate(self, t):
        self.integral += len(self.queue) * (t - self.last)
        self.last = t

    def _start(self, caller, idx, t):
        """Agent idx+1 starts service with caller at time t (rule R1 or R2)."""
        agent = idx + 1
        s = self._service_time(agent)
        self.servers[idx] = {
            "id": caller["id"],
            "arr": caller["arr"],
            "start": t,
            "total": s,
            "end": t + s,
        }
        self.starts.append((t - caller["arr"], agent))
        if self.record:
            self.events.append((t, "start", caller["id"], agent))

    # ---- rules ---------------------------------------------------------
    def _arrive(self, cid, t):
        """Rule R1: a caller arrives at time t."""
        if self.record:
            self.events.append((t, "arrive", cid, None))
        caller = {"arr": t, "id": cid}
        # Step 1
        if self.servers[0] is None:
            self._start(caller, 0, t)
        elif self.servers[1] is None:
            self._start(caller, 1, t)
        else:
            self.queue.append(caller)
        # Step 2 (checked only at arrivals)
        if len(self.queue) >= 4 and self.servers[2] is None:
            head = self.queue.pop(0)
            self._start(head, 2, t)

    def _finish(self, idx, t):
        """Rule R2: agent idx+1 finishes its call at time t."""
        srv = self.servers[idx]
        if self.record:
            self.events.append((t, "depart", srv["id"], idx + 1))
        # Step 1
        if self.queue:
            head = self.queue.pop(0)
            self._start(head, idx, t)
        else:
            # Step 2: Agent 1/2 becomes free; Agent 3 goes to the back office.
            self.servers[idx] = None

    # ---- main loop -----------------------------------------------------
    def run(self):
        ai = 0
        n = len(self.arrivals)
        while True:
            cand = [s["end"] for s in self.servers if s is not None]
            if ai < n:
                cand.append(self.arrivals[ai][0])
            if not cand:
                break
            t = min(cand)
            if t >= self.t_stop:
                break
            self._integrate(t)
            # Completions due at t, in agent order, each followed by R2.
            while True:
                due = [i for i in range(3)
                       if self.servers[i] is not None and self.servers[i]["end"] <= t]
                if not due:
                    break
                self._finish(due[0], t)
            # Arrivals due at t, in order, each followed by R1.
            while ai < n and self.arrivals[ai][0] <= t:
                at, cid = self.arrivals[ai]
                ai += 1
                self._arrive(cid, at)
        self._integrate(self.t_stop)

    def outputs(self):
        waits = [w for w, _ in self.starts]
        n = len(waits)
        if n == 0:
            y1 = y2 = y3 = _NAN
        else:
            y1 = float(sum(waits) / n)
            y2 = float(sum(1 for _, a in self.starts if a == 3) / n)
            y3 = float(sum(1 for w in waits if w > 2.0) / n)
        dur = self.t_stop - self.t_start
        y4 = float(self.integral / dur) if dur > 0 else _NAN
        return (y1, y2, y3, y4)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
    p = _DEFAULT_PARAMS if params is None else params
    mu = float(p["service_mu"])
    sigma = float(p["service_sigma"])
    period = int(period)
    if not 0 <= period < 16:
        raise ValueError(f"period out of range: {period}")

    t_start = float(t_start)
    t_stop = float(t_stop)
    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_srv = fixed.get("service")

    ids = state.get("ids") or {}
    q_ids = ids.get("queue")
    s_ids = ids.get("servers")

    # ---- initial queue and servers ---------------------------------------
    queue = []
    for k, c in enumerate(state.get("queue") or []):
        cid = q_ids[k] if q_ids is not None else -(k + 1)
        queue.append({"arr": float(c["arr"]), "id": cid})

    servers = [None, None, None]
    for idx in range(3):
        s = state["servers"][idx]
        if s is None:
            continue
        if s_ids is not None:
            cid = s_ids[idx]
        else:
            cid = -100 - idx
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _draw_total_given_elapsed(e, mu, sigma, rng)
        else:
            total = float(total)
        start = t_start - e
        servers[idx] = {
            "id": cid,
            "arr": float(s["arr"]),
            "start": start,
            "total": total,
            "end": max(start + total, t_start),
        }

    # ---- arrivals in [t_start, t_stop) -----------------------------------
    if fixed_arr is not None:
        times = sorted(float(x) for x in fixed_arr)
        arrivals = [(t, i) for i, t in enumerate(times) if t_start <= t < t_stop]
    else:
        rate = float(p["arrival_rates"][period])
        arrivals = []
        if rate > 0.0:
            t = t_start
            cid = 0
            while True:
                t += float(rng.exponential(1.0 / rate))
                if t >= t_stop:
                    break
                arrivals.append((t, cid))
                cid += 1

    sim = _PeriodSim(queue, servers, arrivals, mu, sigma, rng,
                     fixed_srv, t_start, t_stop, record)
    sim.run()
    out = {"y": sim.outputs()}

    if record:
        out["events"] = sim.events
        end_queue = [{"arr": c["arr"]} for c in sim.queue]
        end_servers = []
        for s in sim.servers:
            if s is None:
                end_servers.append(None)
            else:
                end_servers.append({
                    "arr": s["arr"],
                    "elapsed": t_stop - s["start"],
                    "total": s["total"],
                })
        out["state"] = {
            "queue": end_queue,
            "servers": end_servers,
            "ids": {
                "queue": [c["id"] for c in sim.queue],
                "servers": [None if s is None else s["id"] for s in sim.servers],
            },
        }
    return out
