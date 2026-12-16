"""Discrete-event simulation of the help desk (see CLAUDE.md, System description).

Two servers, one FCFS queue holding at most 6 waiting customers (customers in
service do not count). Service requirements are lognormal, S = exp(M + sigma Z).
R1: Server 1 takes the queue front when idle and the queue is non-empty
    (checked when Server 1 frees and when a customer joins the queue).
R2: Server 2 takes the queue front when idle and >= 3 customers are waiting
    (checked when Server 2 frees and when a customer joins the queue).
Times are in minutes relative to the period start.
"""
import json
import math
import os

from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

QUEUE_CAPACITY = 6
R2_THRESHOLD = 3


class _Sim:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop, record):
        self.rng = rng
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)
        self.record = record
        self.lam = float(params["lambda"][period])
        self.M = float(params["M"])
        self.sigma = float(params["sigma"])

        # Service requirements: fixed list consumed in order, then simulated.
        svc = fixed.get("service")
        self.svc_list = None if svc is None else [float(x) for x in svc]
        self.svc_pos = 0

        self.queue = []          # list of [customer_id, arrival_time], front first
        self.srv = [None, None]  # each: dict(id, arr, begin, dep, total)

        self.events = [] if record else None
        self.n_balk = 0
        self.y1_sum = 0.0
        self.y1_count = 0
        self.busy2 = 0.0         # time Server 2 holds a customer, within window

        self._init_state(state)
        self.arrivals = self._build_arrivals(fixed.get("arrivals"))
        self.arr_ptr = 0

    # ------------------------------------------------------------------ init
    def _init_state(self, state):
        ids = state.get("ids") or {}
        q_state = state.get("queue") or []
        q_ids = ids.get("queue")
        if q_ids is None:
            q_ids = [-(k + 1) for k in range(len(q_state))]
        for k, a in enumerate(q_state):
            self.queue.append([int(q_ids[k]), float(a)])

        s_state = state.get("servers") or [None, None]
        s_ids = ids.get("servers")
        if s_ids is None:
            s_ids = [-100, -101]
        for i in range(2):
            s = s_state[i] if i < len(s_state) else None
            if s is None:
                continue
            e = float(s["elapsed"])
            begin = self.t_start - e
            if s.get("total") is None:
                # Lognormal, conditional on exceeding the elapsed service e:
                # U ~ Uniform(F(e), 1), total = F^-1(U).
                total = self._draw_total_given_exceeds(e)
                rem = total - e
            else:
                total = float(s["total"])
                rem = total - e
            rem = max(rem, 0.0)
            self.srv[i] = {
                "id": int(s_ids[i]),
                "arr": float(s["arr"]),
                "begin": begin,
                "dep": self.t_start + rem,
                "total": total,
            }

    def _build_arrivals(self, fixed_arr):
        """Return sorted list of (time, id) for arrivals in [t_start, t_stop)."""
        if fixed_arr is not None:
            pairs = [(float(t), i) for i, t in enumerate(fixed_arr)]
        else:
            pairs = []
            if self.lam > 0.0:
                t = self.t_start
                k = 0
                while True:
                    t += float(self.rng.exponential(1.0 / self.lam))
                    if t >= self.t_stop:
                        break
                    pairs.append((t, k))
                    k += 1
        pairs = [(t, i) for (t, i) in pairs if self.t_start <= t < self.t_stop]
        pairs.sort(key=lambda p: (p[0], p[1]))
        return pairs

    # --------------------------------------------------------------- helpers
    def _log(self, t, event, cid, server):
        if self.record:
            self.events.append((float(t), event, int(cid), server))

    def _F(self, x):
        """Lognormal CDF with fitted (M, sigma); F(x) = 0 for x <= 0."""
        if x <= 0.0:
            return 0.0
        return float(ndtr((math.log(x) - self.M) / self.sigma))

    def _draw_total_given_exceeds(self, e):
        """Draw total = F^-1(U), U ~ Uniform(F(e), 1), so that total > e."""
        Fe = self._F(e)
        if Fe >= 1.0:
            return e  # numerically no room above e; remaining time is 0
        while True:
            U = Fe + (1.0 - Fe) * float(self.rng.random())
            if 0.0 < U < 1.0:
                break
        total = math.exp(self.M + self.sigma * float(ndtri(U)))
        return max(total, e)

    def _next_service(self):
        if self.svc_list is not None and self.svc_pos < len(self.svc_list):
            v = self.svc_list[self.svc_pos]
            self.svc_pos += 1
            return v
        return float(math.exp(self.M + self.sigma * float(self.rng.standard_normal())))

    def _start(self, i, cid, arr, t):
        S = self._next_service()
        self.srv[i] = {"id": cid, "arr": arr, "begin": t, "dep": t + S, "total": S}
        self._log(t, "start", cid, i + 1)

    def _check_r1(self, t):
        if self.srv[0] is None and self.queue:
            cid, arr = self.queue.pop(0)
            self._start(0, cid, arr, t)

    def _check_r2(self, t):
        if self.srv[1] is None and len(self.queue) >= R2_THRESHOLD:
            cid, arr = self.queue.pop(0)
            self._start(1, cid, arr, t)

    # ---------------------------------------------------------------- events
    def _depart(self, i, t):
        s = self.srv[i]
        self.srv[i] = None
        self.y1_sum += t - s["arr"]
        self.y1_count += 1
        self._log(t, "depart", s["id"], i + 1)
        if i == 1:
            self.busy2 += t - max(s["begin"], self.t_start)
            self._check_r2(t)
        else:
            self._check_r1(t)

    def _arrive(self, t, cid):
        if len(self.queue) >= QUEUE_CAPACITY:
            self.n_balk += 1
            self._log(t, "balk", cid, None)
            return
        self.queue.append([cid, t])
        self._log(t, "arrive", cid, None)
        self._check_r1(t)
        self._check_r2(t)

    # ------------------------------------------------------------------ run
    def run(self):
        inf = math.inf
        while True:
            # Earliest departure (ties: Server 1 before Server 2).
            t_dep, i_dep = inf, None
            for i in range(2):
                if self.srv[i] is not None and self.srv[i]["dep"] < t_dep:
                    t_dep, i_dep = self.srv[i]["dep"], i
            t_arr = self.arrivals[self.arr_ptr][0] if self.arr_ptr < len(self.arrivals) else inf
            t_next = min(t_dep, t_arr)
            if t_next == inf or t_next >= self.t_stop:
                break
            # Departures at time t are processed before arrivals at time t.
            if t_dep <= t_arr:
                self._depart(i_dep, t_dep)
            else:
                _, cid = self.arrivals[self.arr_ptr]
                self.arr_ptr += 1
                self._arrive(t_arr, cid)

        # Server 2 busy time up to t_stop for a service still in progress.
        if self.srv[1] is not None:
            self.busy2 += self.t_stop - max(self.srv[1]["begin"], self.t_start)

        width = self.t_stop - self.t_start
        y1 = self.y1_sum / self.y1_count if self.y1_count > 0 else float("nan")
        y2 = self.busy2 / width
        return y1, y2

    def end_state(self):
        servers = []
        s_ids = []
        for s in self.srv:
            if s is None:
                servers.append(None)
                s_ids.append(None)
            else:
                servers.append({
                    "arr": s["arr"],
                    "elapsed": self.t_stop - s["begin"],
                    "total": s["total"],
                })
                s_ids.append(s["id"])
        return {
            "queue": [a for (_, a) in self.queue],
            "servers": servers,
            "ids": {"queue": [c for (c, _) in self.queue], "servers": s_ids},
        }


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    if not t_stop > t_start:
        raise ValueError("t_stop must be greater than t_start")
    fixed = fixed or {}
    sim = _Sim(state, period, fixed, rng, params, t_start, t_stop, record)
    y1, y2 = sim.run()
    out = {"y": (y1, y2), "n_balk": sim.n_balk}
    if record:
        out["events"] = sim.events
        out["state"] = sim.end_state()
    return out
