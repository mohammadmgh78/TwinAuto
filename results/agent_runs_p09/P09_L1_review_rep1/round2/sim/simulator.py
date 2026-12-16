"""Discrete-event simulator of the help desk (System description in CLAUDE.md).

Times are in minutes from the period start. Agents 1 and 2 always answer.
Agent 3 is in the back office, on the phones serving a call, or on the phones
and idle (idle for at most 10 minutes, then it returns to the back office, rule R3).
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
_IDLE_LIMIT = 10.0  # minutes Agent 3 stays idle on the phones (R3)


def _dist_for_agent(p, agent):
    """(mu, sigma) of the lognormal service distribution of an agent."""
    if agent in (1, 2):
        return float(p["service_mu12"]), float(p["service_sigma12"])
    return float(p["service_mu3"]), float(p["service_sigma3"])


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


def _last_completion_agent3(today):
    """Time of Agent 3's most recent call completion today, or None."""
    if not today:
        return None
    agents = today.get("agents")
    if agents is not None and len(agents) >= 3 and agents[2] is not None:
        lc = agents[2].get("last_completion")
        if lc is not None:
            return float(lc)
        return None
    last = None
    for c in today.get("completions") or []:
        if int(c[1]) == 3:
            last = float(c[0])
    return last


class _PeriodSim:
    def __init__(self, queue, servers, arrivals, params, rng, fixed_srv,
                 a3_on, a3_idle, t_start, t_stop, record):
        self.queue = queue            # list of {'arr', 'id'}, earliest first
        self.servers = servers        # 3 entries: None or {'id','arr','start','total','end'}
        self.arrivals = arrivals      # list of (time, id), sorted by time, all in [t_start, t_stop)
        self.params = params
        self.rng = rng
        self.fixed_srv = fixed_srv    # dict agent -> list, or None
        self.ptr = {1: 0, 2: 0, 3: 0}
        self.a3_on = a3_on            # Agent 3 on the phones (serving or idle)
        self.a3_idle = a3_idle        # start of Agent 3's idle period, or None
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
        mu, sigma = _dist_for_agent(self.params, agent)
        return math.exp(mu + sigma * float(self.rng.standard_normal()))

    def _integrate(self, t):
        self.integral += len(self.queue) * (t - self.last)
        self.last = t

    def _start(self, caller, idx, t):
        """Agent idx+1 starts service with caller at time t (R1 or R2)."""
        agent = idx + 1
        s = self._service_time(agent)
        self.servers[idx] = {
            "id": caller["id"],
            "arr": caller["arr"],
            "start": t,
            "total": s,
            "end": t + s,
        }
        if idx == 2:
            self.a3_on = True
            self.a3_idle = None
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
        elif self.a3_idle is not None:
            self._start(caller, 2, t)
        else:
            self.queue.append(caller)
        # Step 2 (checked only at arrivals)
        if len(self.queue) >= 4 and not self.a3_on:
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
            # Step 2
            self.servers[idx] = None
            if idx == 2:
                # Agent 3 becomes idle on the phones; idle period starts at t.
                self.a3_on = True
                self.a3_idle = t

    # ---- main loop -----------------------------------------------------
    def run(self):
        ai = 0
        n = len(self.arrivals)
        while True:
            cand = [s["end"] for s in self.servers if s is not None]
            if ai < n:
                cand.append(self.arrivals[ai][0])
            if self.a3_idle is not None:
                cand.append(self.a3_idle + _IDLE_LIMIT)
            if not cand:
                break
            t = min(cand)
            if t >= self.t_stop:
                break
            self._integrate(t)
            # 1. Completions due at t, in agent order, each followed by R2.
            while True:
                due = [i for i in range(3)
                       if self.servers[i] is not None and self.servers[i]["end"] <= t]
                if not due:
                    break
                self._finish(due[0], t)
            # 2. Arrivals due at t, in order, each followed by R1.
            while ai < n and self.arrivals[ai][0] <= t:
                at, cid = self.arrivals[ai]
                ai += 1
                self._arrive(cid, at)
            # 3. R3: Agent 3 returns to the back office if its idle time is up.
            if self.a3_idle is not None and self.a3_idle + _IDLE_LIMIT <= t:
                self.a3_on = False
                self.a3_idle = None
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
        cid = s_ids[idx] if s_ids is not None else -100 - idx
        e = float(s["elapsed"])
        mu, sigma = _dist_for_agent(p, idx + 1)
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

    # Agent 3 status at t_start: serving (from servers), idle, or back office.
    # Idle: not serving, and its most recent completion is no more than
    # 10 minutes before t_start (its return is then due at that completion + 10).
    a3_on = servers[2] is not None
    a3_idle = None
    if servers[2] is None:
        tc = _last_completion_agent3(state.get("today"))
        if tc is not None and t_start - tc <= _IDLE_LIMIT:
            a3_on = True
            a3_idle = tc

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

    sim = _PeriodSim(queue, servers, arrivals, p, rng, fixed_srv,
                     a3_on, a3_idle, t_start, t_stop, record)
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
