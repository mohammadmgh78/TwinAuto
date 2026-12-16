"""Discrete-event simulator of the help desk.

Implements the System description in CLAUDE.md exactly:
  * capacity 8 in system, balking at N >= 8 (N = waiting + in service);
  * Server 1 starts whenever idle and queue non-empty;
    Server 2 starts whenever idle and at least 3 customers are waiting;
  * non-preemptive service; service requirements from `fixed['service']`
    in order for starts at or after t_start, else lognormal draws;
  * customers in service at t_start with unknown total: lognormal requirement
    drawn from the distribution conditioned on exceeding elapsed e
    (u ~ U(F(e), 1), requirement = F^-1(u));
  * departures before arrivals at the same instant, S1 before S2;
  * outputs y1, y2, n_balk over [t_start, t_stop), and optional events/state.
"""
import json
import math
import os

from scipy.stats import norm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "params.json"), encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

CAPACITY = 8
S2_THRESHOLD = 3
INF = float("inf")
NAN = float("nan")


class _Lognormal:
    """Lognormal service distribution: ln X ~ Normal(mu, sigma^2)."""

    def __init__(self, mu, sigma):
        self.mu = float(mu)
        self.sigma = float(sigma)

    def cdf(self, x):
        if x <= 0.0:
            return 0.0
        return float(norm.cdf((math.log(x) - self.mu) / self.sigma))

    def ppf(self, u):
        return math.exp(self.mu + self.sigma * float(norm.ppf(u)))


class _Sim:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop, record):
        self.rng = rng
        self.period = period
        self.params = params
        self.svc = _Lognormal(params["service_mu"], params["service_sigma"])
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)
        self.record = record
        self.events = []

        fixed = fixed or {}
        self.fixed_svc = None if fixed.get("service") is None else [float(x) for x in fixed["service"]]
        self.svc_ptr = 0

        # --- waiting queue: list of (arrival_time, customer_id), front first
        ids = state.get("ids")
        q_arr = [float(a) for a in state.get("queue", [])]
        q_ids = None
        if ids is not None and ids.get("queue") is not None:
            q_ids = list(ids["queue"])
        if q_ids is None:
            q_ids = [-(i + 1) for i in range(len(q_arr))]
        self.queue = [(q_arr[i], int(q_ids[i])) for i in range(len(q_arr))]

        # --- servers: None or dict(arr, cid, seg, base_e, total, depart)
        #     seg = start of the current busy segment (t_start for customers
        #     already in service), base_e = elapsed service at seg,
        #     elapsed(T) = base_e + (T - seg).
        s_ids = None
        if ids is not None and ids.get("servers") is not None:
            s_ids = list(ids["servers"])
        default_sid = [-100, -101]
        self.srv = [None, None]
        for k in (0, 1):
            s = state["servers"][k]
            if s is None:
                continue
            if s_ids is not None and s_ids[k] is not None:
                cid = int(s_ids[k])
            else:
                cid = default_sid[k]
            e = float(s["elapsed"])
            if s.get("total") is not None:
                total = float(s["total"])
            else:
                total = self._conditional_requirement(e)
            rem = max(total - e, 0.0)
            self.srv[k] = {
                "arr": float(s["arr"]),
                "cid": cid,
                "seg": self.t_start,
                "base_e": e,
                "total": total,
                "depart": self.t_start + rem,
            }

        # --- arrivals to be processed: list of (time, customer_id), sorted
        if fixed.get("arrivals") is not None:
            arr_list = [float(x) for x in fixed["arrivals"]]
            order = sorted(range(len(arr_list)), key=lambda i: (arr_list[i], i))
            self.pending = [(arr_list[i], i) for i in order if arr_list[i] >= self.t_start]
        else:
            self.pending = []
            lam = float(params["arrival_rates"][period])
            if lam > 0.0:
                t = self.t_start
                n = 0
                while True:
                    t += self.rng.exponential(1.0 / lam)
                    if t >= self.t_stop:
                        break
                    self.pending.append((t, n))
                    n += 1
        self.ai = 0

        # --- outputs
        self.y1_sum = 0.0
        self.y1_n = 0
        self.n_balk = 0
        self.busy2 = 0.0

    # ------------------------------------------------------------------
    def _conditional_requirement(self, e):
        """Full requirement of a customer in service at t_start with elapsed e:
        u ~ U(F(e), 1), requirement = F^-1(u). Unconditional when e = 0."""
        f_e = self.svc.cdf(e)
        if f_e >= 1.0:
            # numerically exhausted tail: no remaining service
            return e
        u = self.rng.uniform(f_e, 1.0)
        if u <= 0.0:
            u = math.nextafter(0.0, 1.0)
        x = self.svc.ppf(u)
        if not math.isfinite(x):
            return e
        return x

    def _rec(self, t, ev, cid, server):
        if self.record:
            self.events.append((t, ev, cid, server))

    def _n_in_system(self):
        return len(self.queue) + sum(1 for s in self.srv if s is not None)

    def _dispatch(self, t):
        while True:
            started = False
            if self.srv[0] is None and len(self.queue) >= 1:
                self._start(0, t)
                started = True
            if self.srv[1] is None and len(self.queue) >= S2_THRESHOLD:
                self._start(1, t)
                started = True
            if not started:
                break

    def _start(self, k, t):
        arr, cid = self.queue.pop(0)
        if self.fixed_svc is not None and self.svc_ptr < len(self.fixed_svc):
            total = self.fixed_svc[self.svc_ptr]
            self.svc_ptr += 1
        else:
            total = float(self.rng.lognormal(self.svc.mu, self.svc.sigma))
        self.srv[k] = {
            "arr": arr,
            "cid": cid,
            "seg": t,
            "base_e": 0.0,
            "total": total,
            "depart": t + total,
        }
        self._rec(t, "start", cid, k + 1)

    def _depart(self, k, t):
        s = self.srv[k]
        self.srv[k] = None
        self._rec(t, "depart", s["cid"], k + 1)
        if self.t_start <= t < self.t_stop:
            self.y1_sum += t - s["arr"]
            self.y1_n += 1
        if k == 1:
            self.busy2 += t - s["seg"]
        self._dispatch(t)

    def _arrive(self, t):
        at, cid = self.pending[self.ai]
        self.ai += 1
        if self._n_in_system() >= CAPACITY:
            self.n_balk += 1
            self._rec(t, "balk", cid, None)
        else:
            self.queue.append((t, cid))
            self._rec(t, "arrive", cid, None)
            self._dispatch(t)

    def run(self):
        while True:
            d1 = self.srv[0]["depart"] if self.srv[0] is not None else INF
            d2 = self.srv[1]["depart"] if self.srv[1] is not None else INF
            a = self.pending[self.ai][0] if self.ai < len(self.pending) else INF
            t = min(d1, d2, a)
            if t == INF or t >= self.t_stop:
                break
            # departures first (S1 before S2), then arrivals in order
            if d1 == t:
                self._depart(0, t)
            elif d2 == t:
                self._depart(1, t)
            else:
                self._arrive(t)

        # Server 2 busy time up to t_stop for a service still in progress
        if self.srv[1] is not None:
            self.busy2 += self.t_stop - self.srv[1]["seg"]

        window = self.t_stop - self.t_start
        y1 = self.y1_sum / self.y1_n if self.y1_n > 0 else NAN
        y2 = self.busy2 / window if window > 0 else 0.0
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
                    "elapsed": s["base_e"] + (self.t_stop - s["seg"]),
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
    {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    sim = _Sim(state, period, fixed, rng, params, t_start, t_stop, record)
    y1, y2 = sim.run()
    out = {"y": (y1, y2), "n_balk": int(sim.n_balk)}
    if record:
        out["events"] = list(sim.events)
        out["state"] = sim.end_state()
    return out
