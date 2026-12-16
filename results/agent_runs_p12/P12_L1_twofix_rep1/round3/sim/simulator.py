"""Discrete-event simulation of the warehouse (two pickers, one packer).

Logic and input models follow the System description in CLAUDE.md.
"""
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

TOL = 1e-6  # minutes, used for window boundaries
PICK_PACK_LIMIT = 4  # pickers may start only if pack queue holds fewer than this
PICK_QUEUE_RELEASE = 3  # a picker may start if the pick queue holds at least this many orders
PICK_WAIT_RELEASE = 6.0  # ... or if the head order has waited at least this long (minutes)

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), "r", encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _lognormal_total(elapsed, mu, sigma, rng):
    """Full pick time from the lognormal distribution, conditioned on exceeding `elapsed`.
    With elapsed = 0 this is an unconditioned draw."""
    if elapsed > 0.0:
        F = float(ndtr((math.log(elapsed) - mu) / sigma))
    else:
        F = 0.0
    U = rng.uniform(F, 1.0)
    U = min(U, float(np.nextafter(1.0, 0.0)))
    return math.exp(mu + sigma * float(ndtri(U)))


class _Run:
    def __init__(self, state, fixed, rng, params, t_start, t_stop):
        self.rng = rng
        self.mu = float(params["pick_mu"])
        self.sigma = float(params["pick_sigma"])
        self.pack_mu = float(params["pack_mu"])
        self.pack_sigma = float(params["pack_sigma"])
        self.size_values = list(params["size_values"])
        self.size_probs = np.asarray(params["size_probs"], dtype=float)
        self.size_probs = self.size_probs / self.size_probs.sum()
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)

        self.fixed_srv = fixed.get("service") if fixed else None
        self.srv_pos = {1: 0, 2: 0, 3: 0}

        self.queue = [dict(o) for o in state["queue"]]
        self.pack_queue = [dict(o) for o in state["pack_queue"]]

        # busy[s]: None or dict with order fields, 'total' and absolute 'end' time
        self.busy = {1: None, 2: None, 3: None}
        for s in (1, 2, 3):
            so = state["servers"][s - 1]
            if so is None:
                continue
            elapsed = float(so["elapsed"])
            total = so.get("total")
            if s == 3:
                if total is None:
                    total = _lognormal_total(elapsed, self.pack_mu, self.pack_sigma, rng)
                else:
                    total = float(total)
                remaining = total - elapsed
            else:
                if total is None:
                    total = _lognormal_total(elapsed, self.mu, self.sigma, rng)
                else:
                    total = float(total)
                remaining = total - elapsed
            remaining = max(0.0, remaining)
            self.busy[s] = {
                "id": so["id"], "arr": so["arr"], "q": so["q"], "size": so["size"],
                "total": total, "end": self.t_start + remaining,
            }

        self.next_id0 = int(state["next_id"])
        self.arrivals = self._fixed_arrivals(fixed)  # None if arrivals are simulated
        self.ai = 0

        self.events = []
        self.next_check = None  # instant at which a picker's wait release is reached (not an event)
        self.inputs_arrivals = []
        self.inputs_service = {1: [], 2: [], 3: []}
        self.pick_waits = []
        self.pack_flow_times = []
        self.integral = 0.0
        self.last_t = self.t_start

    def _fixed_arrivals(self, fixed):
        t0, t1 = self.t_start, self.t_stop
        fixed_arr = fixed.get("arrivals")
        if fixed_arr is None:
            return None
        arr = [
            {"t": float(a["t"]), "id": a["id"], "size": a["size"]}
            for a in fixed_arr
            if float(a["t"]) >= t0 - TOL and float(a["t"]) < t1 - TOL
        ]
        arr.sort(key=lambda a: a["t"])
        return arr

    def _next_service(self, server):
        fixed_srv = self.fixed_srv
        if fixed_srv is not None:
            lst = fixed_srv.get(str(server)) or []
            i = self.srv_pos[server]
            if i < len(lst):
                self.srv_pos[server] = i + 1
                return float(lst[i])
        if server == 3:
            return _lognormal_total(0.0, self.pack_mu, self.pack_sigma, self.rng)
        return _lognormal_total(0.0, self.mu, self.sigma, self.rng)

    def _start_picker(self, s, t):
        order = self.queue.pop(0)
        wait = t - order["arr"]
        svc = self._next_service(s)
        self.busy[s] = {
            "id": order["id"], "arr": order["arr"], "q": order["q"],
            "size": order["size"], "total": svc, "end": t + svc,
        }
        self.events.append((t, "start", order["id"], s))
        self.inputs_service[s].append(svc)
        self.pick_waits.append(wait)

    def _start_packer(self, t):
        order = self.pack_queue.pop(0)
        svc = self._next_service(3)
        self.busy[3] = {
            "id": order["id"], "arr": order["arr"], "q": order["q"],
            "size": order["size"], "total": svc, "end": t + svc,
        }
        self.events.append((t, "start", order["id"], 3))
        self.inputs_service[3].append(svc)

    def _picking_released(self, t):
        """A picker may start (apart from being free and the pack condition) if the pick queue
        holds at least PICK_QUEUE_RELEASE orders, or the head order has waited PICK_WAIT_RELEASE."""
        if len(self.queue) >= PICK_QUEUE_RELEASE:
            return True
        return t - self.queue[0]["arr"] >= PICK_WAIT_RELEASE - TOL

    def offer(self, t):
        """Offer loop: repeat passes over servers 1, 2, 3 until a full pass starts nothing.
        Afterwards, schedule the instant at which the head of the pick queue reaches the
        wait release, if a picker is free and waiting for it."""
        while True:
            started = False
            for s in (1, 2):
                if (self.busy[s] is None and self.queue and len(self.pack_queue) < PICK_PACK_LIMIT
                        and self._picking_released(t)):
                    self._start_picker(s, t)
                    started = True
            if self.busy[3] is None and self.pack_queue:
                self._start_packer(t)
                started = True
            if not started:
                break

        self.next_check = None
        if self.queue and len(self.pack_queue) < PICK_PACK_LIMIT and len(self.queue) < PICK_QUEUE_RELEASE \
                and (self.busy[1] is None or self.busy[2] is None):
            tc = self.queue[0]["arr"] + PICK_WAIT_RELEASE
            if tc > t + TOL:
                self.next_check = tc



def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    t_start = float(t_start)
    t_stop = float(t_stop)
    p = int(period)
    lam = float(params["arrival_rates"][p])
    fixed = fixed or {}

    run = _Run(state, fixed, rng, params, t_start, t_stop)

    # Arrivals: fixed list, or generated from the Poisson process on [t_start, t_stop).
    if run.arrivals is None:
        arr = []
        if lam > 0.0:
            nid = run.next_id0
            t = t_start
            while True:
                t += float(rng.exponential(1.0 / lam))
                if t >= t_stop - TOL:
                    break
                nid += 1
                idx = int(rng.choice(len(run.size_values), p=run.size_probs))
                arr.append({"t": t, "id": nid, "size": run.size_values[idx]})
        run.arrivals = arr

    # Offer loop once on the given state, then events.
    run.offer(t_start)
    run.last_t = t_start

    while True:
        # Candidate events: (time, priority, kind, server)
        cands = []
        for s in (1, 2):
            if run.busy[s] is not None:
                cands.append((run.busy[s]["end"], s - 1, "pick", s))
        if run.busy[3] is not None:
            cands.append((run.busy[3]["end"], 2, "pack", 3))
        if run.ai < len(run.arrivals):
            cands.append((run.arrivals[run.ai]["t"], 3, "arr", None))
        if run.next_check is not None:
            cands.append((run.next_check, 4, "check", None))
        if not cands:
            break
        t, _, kind, s = min(cands, key=lambda c: (c[0], c[1]))
        if t >= t_stop - TOL:
            break

        run.integral += len(run.queue) * max(0.0, t - run.last_t)
        run.last_t = t

        if kind == "check":
            # Not an event: the head of the pick queue has reached its wait release.
            run.offer(t)
        elif kind == "pick":
            order = run.busy[s]
            run.busy[s] = None
            run.events.append((t, "depart", order["id"], s))
            run.pack_queue.append({"id": order["id"], "arr": order["arr"], "q": t, "size": order["size"]})
            run.offer(t)
        elif kind == "pack":
            order = run.busy[3]
            run.busy[3] = None
            run.events.append((t, "depart", order["id"], 3))
            run.pack_flow_times.append(t - order["arr"])
            run.offer(t)
        else:
            a = run.arrivals[run.ai]
            run.ai += 1
            run.queue.append({"id": a["id"], "arr": t, "q": t, "size": a["size"]})
            run.events.append((t, "arrive", a["id"], None))
            run.inputs_arrivals.append({"t": t, "id": a["id"], "size": a["size"]})
            run.offer(t)

    run.integral += len(run.queue) * max(0.0, t_stop - run.last_t)

    # Outputs over [t_start, t_stop)
    nan = float("nan")
    waits = run.pick_waits
    y1 = float(np.mean(waits)) if waits else nan
    flows = run.pack_flow_times
    y2 = float(np.mean(flows)) if flows else nan
    y3 = float(sum(1 for w in waits if w > 10.0) / len(waits)) if waits else nan
    span = t_stop - t_start
    y4 = float(run.integral / span) if span > 0 else nan
    out = {"y": (y1, y2, y3, y4)}

    if record:
        servers_out = []
        for s in (1, 2, 3):
            b = run.busy[s]
            if b is None:
                servers_out.append(None)
            else:
                elapsed = b["total"] - (b["end"] - t_stop)
                elapsed = min(max(elapsed, 0.0), b["total"])
                servers_out.append({
                    "id": b["id"], "arr": b["arr"], "q": b["q"], "size": b["size"],
                    "elapsed": float(elapsed), "total": float(b["total"]),
                })
        out["events"] = run.events
        out["state"] = {
            "next_id": run.next_id0 + len(run.inputs_arrivals),
            "queue": run.queue,
            "pack_queue": run.pack_queue,
            "servers": servers_out,
        }
        out["inputs"] = {
            "arrivals": run.inputs_arrivals,
            "service": {str(s): list(run.inputs_service[s]) for s in (1, 2, 3)},
        }
    return out
