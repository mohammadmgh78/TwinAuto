"""Discrete-event simulation of the repair shop over a 30-minute period (or part of it).

Logic follows the System description: three technicians, one unlimited queue,
dispatch in the order server 1, 2, 3 with the type-C-first rule, FIFO by
(arrival time, id), completions before arrivals at the same instant.
Recorded behaviour added to the description: after a work spell of LONG_SPELL
minutes or more, a technician takes a break of BREAK minutes after the completion
that ends the spell (it starts no job in that break).
"""
import json
import math
import os

import numpy as np
from scipy.stats import norm

TOL = 1e-6
TYPES = ("A", "B", "C")
# Technician s (1, 2, 3) can repair these job types.
CAN = {1: ("A", "C"), 2: ("B", "C"), 3: ("A", "B", "C")}
# Break rule: a work spell is a run of a technician's repairs with no idle time between
# them (a start after any idle time begins a new spell). If the spell ends with a
# completion at or after LONG_SPELL minutes from its first start, the technician starts
# no job during the BREAK minutes after that completion.
LONG_SPELL = 60.0
BREAK = 15.0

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


def _spell_state(today):
    """Work-spell bookkeeping per technician, rebuilt from the record of the day.

    Returns (spell_start, last_completion, long): the start of the current spell,
    the time of the last completion, and whether the spell that ended with that
    completion was long (LONG_SPELL or more).
    """
    today = today or {}
    evs = []
    for (t, s, _i, _w) in today.get("starts", []) or []:
        evs.append((float(t), 1, "start", int(s)))
    for (t, s, _i, _v) in today.get("completions", []) or []:
        evs.append((float(t), 0, "comp", int(s)))
    evs.sort(key=lambda e: (e[0], e[1]))
    spell = {1: None, 2: None, 3: None}
    last = {1: None, 2: None, 3: None}
    long = {1: False, 2: False, 3: False}
    for t, _order, kind, s in evs:
        if kind == "start":
            if spell[s] is None or (last[s] is not None and t - last[s] > TOL):
                spell[s] = t
        else:
            ss = spell[s] if spell[s] is not None else t
            last[s] = t
            long[s] = (t - ss) >= LONG_SPELL - TOL
    return spell, last, long


class _Shop:
    """Mutable shop state during one simulated window."""

    def __init__(self, rng, mu, sigma, given_service, events):
        self.rng = rng
        self.mu = mu
        self.sigma = sigma
        self.given = given_service      # dict or None
        self.pos = {1: 0, 2: 0, 3: 0}   # next index into the given service list
        self.queue = []                 # waiting jobs: dicts id, arr, q, type
        self.busy = [None, None, None]  # per server: dict id, arr, q, type, total, end
        self.events = events           # shared list (recorded or not)
        self.starts = []               # (t, server, id, wait)
        self.svc_inputs = {1: [], 2: [], 3: []}
        self.spell_start = {1: None, 2: None, 3: None}
        self.last_c = {1: None, 2: None, 3: None}
        self.long = {1: False, 2: False, 3: False}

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
        cands = [j for j in self.queue if j["type"] in CAN[server]]
        if not cands:
            return None
        cs = [j for j in cands if j["type"] == "C"]
        pool = cs if cs else cands
        return min(pool, key=lambda j: (j["arr"], j["id"]))

    def on_break(self, s, t):
        """End of the break of technician s if it is on break at t, else None."""
        lc = self.last_c[s]
        if lc is not None and self.long[s] and t < lc + BREAK - TOL:
            return lc + BREAK
        return None

    def next_check(self, t):
        """Earliest end of a break of a free technician after t (a check, not an event)."""
        best = None
        for s in (1, 2, 3):
            if self.busy[s - 1] is None:
                u = self.on_break(s, t)
                if u is not None and (best is None or u < best):
                    best = u
        return best

    def complete(self, s, t):
        ss = self.spell_start[s] if self.spell_start[s] is not None else t
        self.last_c[s] = t
        self.long[s] = (t - ss) >= LONG_SPELL - TOL

    def dispatch(self, t, record):
        for s in (1, 2, 3):
            if self.busy[s - 1] is not None:
                continue
            if self.on_break(s, t) is not None:
                continue
            job = self._choose(s)
            if job is None:
                continue
            self.queue = [j for j in self.queue if j is not job]
            if self.spell_start[s] is None or (
                    self.last_c[s] is not None and t - self.last_c[s] > TOL):
                self.spell_start[s] = t
            svc = self._service_requirement(s, job["type"])
            self.busy[s - 1] = dict(job, total=svc, end=t + svc)
            self.svc_inputs[s].append(svc)
            self.starts.append((t, s, job["id"], t - job["arr"]))
            if record:
                self.events.append((t, "start", job["id"], s))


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
    shop = _Shop(rng, mu, sigma, given_svc, events)
    shop.spell_start, shop.last_c, shop.long = _spell_state(state.get("today"))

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
    shop.dispatch(t_start, record)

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

        if best_c is not None and (next_a is None or best_c[0] <= next_a + TOL):
            t, kind = best_c[0], ("c", best_c[1])
        elif next_a is not None:
            t, kind = next_a, ("a", None)
        else:
            t, kind = None, ("x", None)
        # A break ending before the next event is a check: the free servers are offered work.
        t_chk = shop.next_check(last)
        if t_chk is not None and (t is None or t_chk < t - TOL):
            t, kind = t_chk, ("x", None)
        if t is None or t >= t_stop - TOL:
            break

        integral += len(shop.queue) * max(t - last, 0.0)
        last = max(last, t)

        if kind[0] == "c":
            s = kind[1]
            b = shop.busy[s - 1]
            shop.busy[s - 1] = None  # the job leaves the shop when its repair ends
            shop.complete(s, t)
            if record:
                events.append((t, "depart", b["id"], s))
        elif kind[0] == "a":
            a_t, a_id, a_type = arr_list[i_arr]
            i_arr += 1
            shop.queue.append({"id": a_id, "arr": a_t, "q": a_t, "type": a_type})
            processed_arrivals.append({"t": a_t, "id": a_id, "type": a_type})
            if record:
                events.append((a_t, "arrive", a_id, None))
        shop.dispatch(t, record)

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
