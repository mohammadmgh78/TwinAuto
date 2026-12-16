"""Discrete-event simulation of the three-agent help desk (one 30-minute period, or a part of it).

Times are minutes from the start of the period being simulated.
"""
import json
import math
import os
from collections import deque

from scipy.special import ndtr, ndtri

PERIOD_MINUTES = 30.0
NAN = float("nan")

_PARAMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _lognormal(rng, mu, sigma):
    """Unconditioned lognormal service requirement."""
    return math.exp(mu + sigma * rng.standard_normal())


def _lognormal_total_given_elapsed(rng, mu, sigma, elapsed):
    """Full service requirement drawn from the lognormal conditioned on being larger than elapsed.

    With z0 = (ln elapsed - mu) / sigma, the event {Z > z0} has probability q = P(Z > z0).
    Sampling V uniformly on (0, q] and setting Z = -Phi^{-1}(V) gives Z > z0 with the
    right conditional law.
    """
    if elapsed <= 0.0:
        return _lognormal(rng, mu, sigma)
    z0 = (math.log(elapsed) - mu) / sigma
    q = max(float(ndtr(-z0)), 1e-300)
    v = q * (1.0 - rng.random())  # in (0, q]
    z = -float(ndtri(v))
    return math.exp(mu + sigma * z)


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=PERIOD_MINUTES, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_log_mean"])
    sigma = float(params["service_log_sd"])
    lam = float(params["arrival_rate"][period])  # calls per minute

    t_start = float(t_start)
    t_stop = float(t_stop)
    inf = float("inf")

    # ---- customer ids of the state ----
    ids = state.get("ids")
    servers_in = state["servers"]
    if ids is None:
        q_ids = [-(i + 1) for i in range(len(state["queue"]))]
        s_ids = [(-100 - k) if servers_in[k] is not None else None for k in range(3)]
    else:
        q_ids = list(ids["queue"])
        s_ids = list(ids["servers"])

    # ---- initial state ----
    queue = deque()
    for c, cid in zip(state["queue"], q_ids):
        queue.append({"id": cid, "arr": float(c["arr"])})

    servers = [None, None, None]  # None: agent free (agents 1, 2) or in back office (agent 3)
    for k in range(3):
        s = servers_in[k]
        if s is None:
            continue
        elapsed = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            total = _lognormal_total_given_elapsed(rng, mu, sigma, elapsed)
        else:
            total = float(total)
        begin = t_start - elapsed
        depart = max(t_start, begin + total)
        servers[k] = {"id": s_ids[k], "arr": float(s["arr"]), "begin": begin,
                      "total": total, "depart": depart}

    # ---- fixed service requirements ----
    fixed_service = fixed.get("service") if fixed is not None else None
    svc_lists = {}
    svc_idx = {}
    if fixed_service is not None:
        for k in (1, 2, 3):
            svc_lists[k] = [float(x) for x in fixed_service.get(str(k), [])]
            svc_idx[k] = 0

    def next_service(agent):
        if agent in svc_lists and svc_idx[agent] < len(svc_lists[agent]):
            v = svc_lists[agent][svc_idx[agent]]
            svc_idx[agent] += 1
            return v
        return _lognormal(rng, mu, sigma)

    # ---- arrivals: list of (time, id), sorted by time ----
    arrivals = []
    fixed_arr = fixed.get("arrivals") if fixed is not None else None
    if fixed_arr is not None:
        times = sorted(float(x) for x in fixed_arr)
        for cid, t in enumerate(times):  # id = position among all arrivals of the period
            if t >= t_start:
                arrivals.append((t, cid))
    else:
        if lam > 0.0:
            next_id = 0
            t = t_start
            while True:
                t += rng.exponential(1.0 / lam)
                if t >= t_stop:
                    break
                arrivals.append((t, next_id))
                next_id += 1
    n_arr = len(arrivals)
    a_idx = 0

    events = [] if record else None
    starts = []  # (time, agent, wait) for calls starting service in the window
    area = 0.0  # integral of queue length over the window
    last_t = t_start

    def start(k, caller, t):
        """Agent index k (0-based) starts serving the caller at time t."""
        wait = t - caller["arr"]
        agent = k + 1
        if events is not None:
            events.append((t, "start", caller["id"], agent))
        starts.append((t, agent, wait))
        total = next_service(agent)
        servers[k] = {"id": caller["id"], "arr": caller["arr"], "begin": t,
                      "total": total, "depart": t + total}

    # ---- event loop ----
    while True:
        # earliest completion (ties between agents: lowest number first)
        c_t, c_k = inf, None
        for k in range(3):
            s = servers[k]
            if s is not None and s["depart"] < c_t:
                c_t, c_k = s["depart"], k
        a_t = arrivals[a_idx][0] if a_idx < n_arr else inf

        if c_k is None and a_t == inf:
            break
        # completions first at the same instant
        if c_k is not None and c_t <= a_t:
            t, kind = c_t, "depart"
        else:
            t, kind = a_t, "arrive"
        if t >= t_stop:
            break

        area += len(queue) * (t - last_t)
        last_t = t

        if kind == "depart":
            k = c_k
            s = servers[k]
            servers[k] = None
            if events is not None:
                events.append((t, "depart", s["id"], k + 1))
            # agent 1/2 with nobody waiting: free on the phones;
            # agent 3 with nobody waiting: back to the back office (servers[2] stays None)
            if queue:
                start(k, queue.popleft(), t)
        else:
            _, cid = arrivals[a_idx]
            a_idx += 1
            if events is not None:
                events.append((t, "arrive", cid, None))
            caller = {"id": cid, "arr": t}
            # step 1: lowest-numbered free agent on the phones (agents 1, 2; agent 3 is never free on phones)
            if servers[0] is None:
                start(0, caller, t)
            elif servers[1] is None:
                start(1, caller, t)
            else:
                queue.append(caller)
            # step 2: Agent 3 joins the phones if in the back office and 4 or more are waiting
            if servers[2] is None and len(queue) >= 4:
                start(2, queue.popleft(), t)

    area += len(queue) * (t_stop - last_t)

    # ---- outputs over [t_start, t_stop) ----
    n = len(starts)
    if n == 0:
        y1 = y2 = y3 = NAN
    else:
        waits = [w for (_, _, w) in starts]
        y1 = sum(waits) / n
        y2 = sum(1 for (_, a, _) in starts if a == 3) / n
        y3 = sum(1 for w in waits if w > 2.0) / n
    width = t_stop - t_start
    y4 = area / width if width > 0 else NAN
    out = {"y": (y1, y2, y3, y4)}

    if record:
        out["events"] = events
        out["state"] = {
            "queue": [{"arr": c["arr"]} for c in queue],
            "servers": [
                None if s is None else
                {"arr": s["arr"], "elapsed": t_stop - s["begin"], "total": s["total"]}
                for s in servers
            ],
            "ids": {
                "queue": [c["id"] for c in queue],
                "servers": [None if s is None else s["id"] for s in servers],
            },
        }
    return out
