"""Discrete-event simulator of the call centre (3 agents, P and S customers).

Logic follows the System description exactly. Input models: Poisson arrivals,
Weibull patience, lognormal service (see fit.py).
"""
import json
import math
import os

import numpy as np
from scipy.stats import truncnorm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

W_SHORT = 2.0               # rule 1: wait threshold if a Standard customer hung up < 10 min before t
W_LONG = 5.0                # rule 1: wait threshold otherwise
HANGUP_LOOKBACK = 10.0
INF = math.inf
NAN = float("nan")
_TYPE_ORDER = {"P": 0, "S": 1}


# ---------------------------------------------------------------- input models
def _draw_patience(rng, shape, scale, w=0.0):
    """Total patience X ~ Weibull(shape, scale), conditioned on X > w.
    Returns X (the hang-up happens when the wait reaches X). w=0: unconditioned."""
    a = (w / scale) ** shape if w > 0 else 0.0
    return scale * (a + rng.standard_exponential()) ** (1.0 / shape)


def _draw_service(rng, mu, sigma, e=0.0):
    """Total service requirement ~ lognormal(mu, sigma), conditioned on > e."""
    if e <= 0.0:
        return math.exp(mu + sigma * rng.standard_normal())
    a = (math.log(e) - mu) / sigma
    z = float(truncnorm.rvs(a, np.inf, random_state=rng))
    return math.exp(mu + sigma * z)


def _poisson_times(rng, rate, t0, t1):
    out = []
    if rate <= 0.0:
        return out
    t = t0
    while True:
        t += rng.exponential(1.0 / rate)
        if t >= t1:
            break
        out.append(t)
    return out


# ---------------------------------------------------------------- helpers
def _choose(queue, t, last_s_hang):
    """Pick the waiting customer per the three rules. queue is in arrival order.
    last_s_hang: time of the latest Standard hang-up up to t (today's and this run's)."""
    W = W_SHORT if (t - last_s_hang) < HANGUP_LOOKBACK else W_LONG
    s_idx = next((i for i, c in enumerate(queue) if c["cls"] == "S"), None)
    if s_idx is not None and t - queue[s_idx]["arr"] >= W:
        return queue.pop(s_idx)
    p_idx = next((i for i, c in enumerate(queue) if c["cls"] == "P"), None)
    if p_idx is not None:
        return queue.pop(p_idx)
    if s_idx is not None:
        return queue.pop(s_idx)
    return None


def _n_before_today(today, cls, t_start):
    """Arrivals of cls in this period before t_start, from the day's record."""
    n = 0
    for item in (today or {}).get("arrivals", []):
        t, c = float(item[0]), item[1]
        if c == cls and 0.0 <= t < t_start:
            n += 1
    return n


# ---------------------------------------------------------------- simulator
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    prm = _DEFAULT_PARAMS if params is None else params
    fixed = fixed or {}
    t_start = float(t_start)
    t_stop = float(t_stop)
    period = int(period)

    pat_prm = {X: (float(prm["patience"][X]["shape"]), float(prm["patience"][X]["scale"]))
               for X in ("P", "S")}
    mu = float(prm["service"]["mu"])
    sigma = float(prm["service"]["sigma"])
    rates = prm["arrival_rate"]

    fa = {"P": fixed.get("arrivals_premium"), "S": fixed.get("arrivals_standard")}
    fsvc = fixed.get("service")
    fpat = fixed.get("patience")
    today = state.get("today") or {}

    sim = _Sim(record=record, t_start=t_start, t_stop=t_stop)

    # Latest Standard hang-up before t_start, over the whole day (today's record).
    sim.last_s_hang = max(
        (float(h[0]) for h in today.get("hangups", []) if h[1] == "S"), default=-INF)

    # ---- ids of the state
    ids_in = state.get("ids")
    servers_in = state.get("servers", [None, None, None])
    queue_in = state.get("queue", [])
    if ids_in is not None:
        q_ids = list(ids_in["queue"])
        s_ids = list(ids_in["servers"])
    else:
        q_ids = [-(i + 1) for i in range(len(queue_in))]
        s_ids = [(-100 - i) if servers_in[i] is not None else None for i in range(3)]

    # ---- waiting customers at t_start
    for i, c in enumerate(queue_in):
        arr = float(c["arr"])
        cls = c["cls"]
        if "patience" in c:
            pv = c["patience"]
            hang = INF if pv is None else arr + float(pv)
        else:
            k_c, lam_c = pat_prm[cls]
            hang = arr + _draw_patience(rng, k_c, lam_c, w=max(t_start - arr, 0.0))
        sim.queue.append({"id": q_ids[i], "arr": arr, "cls": cls, "hang": max(hang, t_start)})

    # ---- agents at t_start
    for i, s in enumerate(servers_in):
        if s is None:
            continue
        arr = float(s["arr"])
        cls = s["cls"]
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _draw_service(rng, mu, sigma, e)
        total = float(total)
        start = t_start - e
        end = t_start + max(total - e, 0.0)
        sim.agents[i] = {"id": s_ids[i], "arr": arr, "cls": cls,
                         "start": start, "total": total, "end": end}

    # ---- arrivals in [t_start, t_stop)
    n_before = {}
    for X in ("P", "S"):
        if fa[X] is None:
            n_before[X] = _n_before_today(today, X, t_start)
    entries = []   # (time, typeorder, cls, rank)
    fixed_both = fa["P"] is not None and fa["S"] is not None
    if fixed_both:
        whole = []
        for X in ("P", "S"):
            for r, tt in enumerate(sorted(float(v) for v in fa[X])):
                whole.append((tt, _TYPE_ORDER[X], X, r))
        whole.sort(key=lambda z: (z[0], z[1]))
        for gid, (tt, _o, X, r) in enumerate(whole):
            if t_start <= tt < t_stop:
                entries.append((tt, _TYPE_ORDER[X], X, r, gid))
    else:
        for X in ("P", "S"):
            if fa[X] is not None:
                for r, tt in enumerate(sorted(float(v) for v in fa[X])):
                    if t_start <= tt < t_stop:
                        entries.append((tt, _TYPE_ORDER[X], X, r, None))
            else:
                rate = float(rates[X][period])
                times = _poisson_times(rng, rate, t_start, t_stop)
                for k, tt in enumerate(times):
                    entries.append((tt, _TYPE_ORDER[X], X, n_before[X] + k, None))
        entries.sort(key=lambda z: (z[0], z[1]))

    arrivals = []
    for idx, (tt, _o, X, rank, gid) in enumerate(entries):
        cid = gid if fixed_both else idx
        if fpat is not None and fpat.get(X) is not None and rank < len(fpat[X]):
            pv = fpat[X][rank]
            pat = INF if pv is None else float(pv)
        else:
            k_c, lam_c = pat_prm[X]
            pat = _draw_patience(rng, k_c, lam_c, 0.0)
        arrivals.append({"t": tt, "cls": X, "id": cid, "hang": tt + pat})

    sim.arrivals = arrivals

    # Service requirements for starts in the window: fixed list first, then the model.
    svc_pos = {"i": 0}

    def draw_service():
        i = svc_pos["i"]
        if fsvc is not None and i < len(fsvc):
            svc_pos["i"] = i + 1
            return float(fsvc[i])
        return _draw_service(rng, mu, sigma, 0.0)

    sim.draw_service = draw_service

    sim.run()

    y1, y2, y3, y4 = sim.outputs()
    out = {"y": (y1, y2, y3, y4)}
    if record:
        out["events"] = sim.events
        out["state"] = sim.end_state()
    return out


class _Sim:
    def __init__(self, record, t_start, t_stop):
        self.record = record
        self.t_start = t_start
        self.t_stop = t_stop
        self.queue = []
        self.agents = [None, None, None]
        self.arrivals = []
        self.events = []
        self.waits = {"P": [], "S": []}
        self.hangs = {"P": 0, "S": 0}
        self.draw_service = None
        self.last_s_hang = -INF   # latest Standard hang-up time (today + this run)

    def _ev(self, t, name, cid, agent, cls):
        if self.record:
            self.events.append((t, name, cid, agent, cls))

    def _start(self, t, cust, k):
        total = float(self.draw_service())
        self.agents[k] = {"id": cust["id"], "arr": cust["arr"], "cls": cust["cls"],
                          "start": t, "total": total, "end": t + total}
        self.waits[cust["cls"]].append(t - cust["arr"])
        self._ev(t, "start", cust["id"], k + 1, cust["cls"])

    def run(self):
        arr_i = 0
        n_arr = len(self.arrivals)
        while True:
            cands = []
            if arr_i < n_arr:
                cands.append(self.arrivals[arr_i]["t"])
            for s in self.agents:
                if s is not None:
                    cands.append(s["end"])
            for c in self.queue:
                if c["hang"] < INF:
                    cands.append(c["hang"])
            if not cands:
                break
            t = min(cands)
            if t >= self.t_stop:
                break
            if t < self.t_start:
                t = self.t_start

            # Repeat the three steps at this instant while anything is due at t
            # (only zero-length services or zero-patience calls can cause repeats).
            while True:
                did = False

                # 1. Hang-ups, in order of arrival
                keep = []
                for c in self.queue:
                    if c["hang"] <= t:
                        self.hangs[c["cls"]] += 1
                        if c["cls"] == "S":
                            self.last_s_hang = max(self.last_s_hang, t)
                        self._ev(t, "hangup", c["id"], None, c["cls"])
                        did = True
                    else:
                        keep.append(c)
                self.queue = keep

                # 2. Service completions, in agent order
                for k in range(3):
                    s = self.agents[k]
                    if s is not None and s["end"] <= t:
                        self._ev(t, "depart", s["id"], k + 1, s["cls"])
                        self.agents[k] = None
                        did = True
                        if self.queue:
                            cust = _choose(self.queue, t, self.last_s_hang)
                            if cust is not None:
                                self._start(t, cust, k)

                # 3. Arrivals at t, in the order given
                while arr_i < n_arr and self.arrivals[arr_i]["t"] <= t:
                    a = self.arrivals[arr_i]
                    arr_i += 1
                    did = True
                    self._ev(t, "arrive", a["id"], None, a["cls"])
                    cust = {"id": a["id"], "arr": a["t"], "cls": a["cls"], "hang": a["hang"]}
                    idle = next((k for k in range(3) if self.agents[k] is None), None)
                    if idle is not None:
                        self._start(t, cust, idle)
                    else:
                        self.queue.append(cust)

                if not did:
                    break

    def outputs(self):
        def mean_or_nan(v):
            return float(np.mean(v)) if len(v) else NAN

        def share_or_nan(h, s):
            return float(h) / float(h + s) if (h + s) > 0 else NAN

        y1 = mean_or_nan(self.waits["P"])
        y2 = mean_or_nan(self.waits["S"])
        y3 = share_or_nan(self.hangs["P"], len(self.waits["P"]))
        y4 = share_or_nan(self.hangs["S"], len(self.waits["S"]))
        return y1, y2, y3, y4

    def end_state(self):
        queue = [{"arr": c["arr"], "cls": c["cls"]} for c in self.queue]
        servers = []
        s_ids = []
        for s in self.agents:
            if s is None:
                servers.append(None)
                s_ids.append(None)
            else:
                servers.append({"arr": s["arr"], "cls": s["cls"],
                                "elapsed": self.t_stop - s["start"], "total": s["total"]})
                s_ids.append(s["id"])
        return {"queue": queue, "servers": servers,
                "ids": {"queue": [c["id"] for c in self.queue], "servers": s_ids}}
