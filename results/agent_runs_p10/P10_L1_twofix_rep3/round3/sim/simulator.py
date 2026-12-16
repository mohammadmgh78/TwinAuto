"""Discrete-event simulation of the repair shop over a 30-minute period (or part of it).

Logic follows the System description: three technicians, one unlimited queue,
FIFO by (arrival time, id), type-C-first choice of job, completions before arrivals
at the same instant. The start-or-wait decision (c1) is given by the surrogate in
surrogates/ (fitted to the recorded decisions); the choice of class (c2) is the
description's rule.
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surrogates import surrogate as sg  # loads sim/surrogates/surrogate.json once, at import

TOL = 1e-6
TYPES = ("A", "B", "C")
# Technician s (1, 2, 3) can repair these job types.
CAN = {1: ("A", "C"), 2: ("B", "C"), 3: ("A", "B", "C")}

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _remaining_total(rng, mu, sigma, e):
    """Total service time drawn from the lognormal(mu, sigma) conditioned on exceeding e.

    Inverse-CDF sampling: u uniform on [F(e), 1), total = F^-1(u).
    If F(e) is 1 (numerically), the total equals e (remaining service 0).
    """
    if e <= 0.0:
        F = 0.0
    else:
        F = float(norm.cdf((math.log(e) - mu) / sigma))
    if F >= 1.0 - 1e-12:
        return e
    u = F + (1.0 - F) * rng.random()
    u = min(max(u, 1e-300), 1.0 - 1e-15)
    total = math.exp(mu + sigma * float(norm.ppf(u)))
    return max(total, e)


class _Shop:
    """Mutable shop state during one simulated window."""

    def __init__(self, rng, mu, sigma, given_service, events, record):
        self.rng = rng
        self.mu = mu
        self.sigma = sigma
        self.given = given_service      # dict or None
        self.record = record
        self.pos = {1: 0, 2: 0, 3: 0}   # next index into the given service list
        self.queue = []                 # waiting jobs: dicts id, arr, q, type
        self.busy = [None, None, None]  # per server: dict id, arr, q, type, total, end
        self.events = events           # shared list (recorded or not)
        self.starts = []               # (t, server, id, wait)
        self.svc_inputs = {1: [], 2: [], 3: []}

    def _service_requirement(self, server, job_type):
        if self.given is not None:
            lst = self.given.get(str(server)) or []
            p = self.pos[server]
            if p < len(lst):
                self.pos[server] = p + 1
                return float(lst[p])
        z = self.rng.standard_normal()
        return math.exp(self.mu[job_type] + self.sigma[job_type] * z)

    def _choose(self, server):
        """c2: a waiting type-C job the server can repair (longest waiting), else the longest waiting it can repair."""
        cands = [j for j in self.queue if j["type"] in CAN[server]]
        if not cands:
            return None
        cs = [j for j in cands if j["type"] == "C"]
        pool = cs if cs else cands
        return min(pool, key=lambda j: (j["arr"], j["id"]))

    def _start(self, t, s, job, day):
        self.queue = [j for j in self.queue if j is not job]
        svc = self._service_requirement(s, job["type"])
        self.busy[s - 1] = dict(job, total=svc, end=t + svc)
        self.svc_inputs[s].append(svc)
        self.starts.append((t, s, job["id"], t - job["arr"]))
        day.start(t, s, job["id"], t - job["q"])
        if self.record:
            self.events.append((t, "start", job["id"], s))

    def dispatch(self, t, day):
        """Apply the dispatch rule at time t. c1 (surrogate): free servers in order 1..3 start a job now
        if the surrogate says so. Returns the time of the next check (None if none is due)."""
        for s in (1, 2, 3):
            if self.busy[s - 1] is not None:
                continue
            if not sg.start_now(self._qs(), self._sv(), day, t, s):
                continue
            job = self._choose(s)
            if job is None:
                continue
            self._start(t, s, job, day)
        nxt = None
        for s in (1, 2, 3):
            if self.busy[s - 1] is not None:
                continue
            d = sg.next_start(self._qs(), self._sv(), day, t, s)
            if d is not None and (nxt is None or t + d < nxt):
                nxt = t + d
        return nxt

    def _qs(self):
        return {"queue": self.queue}

    def _sv(self):
        return list(self.busy)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = {k: float(params["service"][k]["mu"]) for k in TYPES}
    sigma = {k: float(params["service"][k]["sigma"]) for k in TYPES}
    lam = float(params["arrival_rate"][int(period)])

    fixed = fixed or {}
    given_arr = fixed.get("arrivals")
    given_svc = fixed.get("service")

    next_id = int(state["next_id"])
    events = []
    shop = _Shop(rng, mu, sigma, given_svc, events, record)
    day = sg.Day(state.get("today", {}))   # a private copy of the day so far

    # Jobs waiting at t_start (copied so the input is not changed).
    shop.queue = [{"id": j["id"], "arr": float(j["arr"]), "q": float(j["q"]),
                   "type": j["type"]} for j in state["queue"]]

    # Jobs in service at t_start.
    for i, s in enumerate(state["servers"]):
        if s is None:
            continue
        k = s["type"]
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _remaining_total(rng, mu[k], sigma[k], e)
        total = float(total)
        rem = max(total - e, 0.0)
        shop.busy[i] = {"id": s["id"], "arr": float(s["arr"]), "q": float(s["q"]),
                        "type": k, "total": total, "end": t_start + rem}

    # Arrivals in the window, sorted by (time, id).
    if given_arr is not None:
        arr_list = sorted(
            [(float(a["t"]), int(a["id"]), a["type"]) for a in given_arr
             if t_start - TOL <= float(a["t"]) < t_stop - TOL],
            key=lambda x: (x[0], x[1]))
    else:
        arr_list = []
        if lam > 0.0:
            t = t_start
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= t_stop - TOL:
                    break
                k = TYPES[int(rng.integers(3))]
                arr_list.append((t, next_id + len(arr_list) + 1, k))

    # Dispatch the given state at t_start.
    check = shop.dispatch(t_start, day)

    i_arr = 0
    processed_arrivals = []
    last = t_start
    integral = 0.0  # integral of the number of waiting jobs over the window
    while True:
        best_c = None  # (end time, server)
        for s in (1, 2, 3):
            b = shop.busy[s - 1]
            if b is not None and (best_c is None or b["end"] < best_c[0]):
                best_c = (b["end"], s)
        next_a = arr_list[i_arr][0] if i_arr < len(arr_list) else None

        cands = [x for x in (best_c[0] if best_c else None, next_a, check) if x is not None]
        if not cands:
            break
        t_min = min(cands)
        if t_min >= t_stop - TOL:
            break

        integral += len(shop.queue) * max(t_min - last, 0.0)
        last = max(last, t_min)

        # Order at the same instant: completions (by server), arrivals (by id), then checks.
        if best_c is not None and best_c[0] <= t_min + TOL:
            t, s = best_c[0], best_c[1]
            b = shop.busy[s - 1]
            shop.busy[s - 1] = None  # the job leaves the shop when its repair ends
            day.complete(t, s, b["id"], b["total"])
            if record:
                events.append((t, "depart", b["id"], s))
        elif next_a is not None and next_a <= t_min + TOL:
            a_t, a_id, a_type = arr_list[i_arr]
            i_arr += 1
            t = a_t
            shop.queue.append({"id": a_id, "arr": a_t, "q": a_t, "type": a_type})
            day.arrive(a_t, a_id, a_type)
            processed_arrivals.append({"t": a_t, "id": a_id, "type": a_type})
            if record:
                events.append((a_t, "arrive", a_id, None))
        else:
            # A check: not an event, not recorded; the free servers are offered work again.
            t = check
        check = shop.dispatch(t, day)

    integral += len(shop.queue) * max(t_stop - last, 0.0)

    # Outputs over the window.
    waits = [w for (_, _, _, w) in shop.starts]
    n = len(waits)
    if n > 0:
        y1 = float(np.mean(waits))
        y2 = sum(1 for (_, s, _, _) in shop.starts if s == 3) / n
        y3 = sum(1 for w in waits if w > 15.0 + TOL) / n
    else:
        y1 = y2 = y3 = float("nan")
    length = t_stop - t_start
    y4 = float(integral / length) if length > 0 else float("nan")
    y = (y1, y2, y3, y4)

    out = {"y": y}
    if record:
        ids = [next_id] + [a["id"] for a in processed_arrivals]
        servers_out = []
        for b in shop.busy:
            if b is None:
                servers_out.append(None)
            else:
                elapsed = b["total"] - (b["end"] - t_stop)
                elapsed = min(max(elapsed, 0.0), b["total"])
                servers_out.append({"id": b["id"], "arr": b["arr"], "q": b["q"],
                                    "type": b["type"], "elapsed": elapsed,
                                    "total": b["total"]})
        out["events"] = events
        out["state"] = {
            "next_id": max(ids),
            "queue": [dict(j) for j in shop.queue],
            "servers": servers_out,
        }
        out["inputs"] = {
            "arrivals": processed_arrivals,
            "service": {str(s): list(shop.svc_inputs[s]) for s in (1, 2, 3)},
        }
    return out
