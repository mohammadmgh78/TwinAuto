"""Discrete-event simulator of the two-server help desk.

Implements the System description in builder/CLAUDE.md. Input-model parameters
(arrival rates per period, lognormal service parameters) are loaded once at
import from sim/params.json unless a params dict is passed in.
"""
import json
import math
from pathlib import Path

from scipy.stats import norm

CAPACITY = 8              # customers in queue + in service, shared by both servers
S2_QUEUE_THRESHOLD = 3    # Server 2 starts a customer only if queue count >= 3

_PARAMS_PATH = Path(__file__).resolve().parent / "params.json"
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)


def _residual_total(e, mu, sigma, rng):
    """Full requirement of a lognormal(mu, sigma) customer with elapsed service e,
    drawn from the law conditioned on exceeding e: u ~ U[F(e), 1), total = F^-1(u)."""
    big_f = float(norm.cdf((math.log(e) - mu) / sigma)) if e > 0.0 else 0.0
    u = big_f + (1.0 - big_f) * float(rng.random())
    u = min(u, 1.0 - 1e-16)  # guard against u rounding to 1.0
    total = math.exp(mu + sigma * float(norm.ppf(u)))
    return max(total, e)     # guard against rounding below e


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False):
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2), 'n_balk': int}, plus 'events' and 'state' when record=True.
    """
    if params is None:
        params = _DEFAULT_PARAMS
    mu = float(params["service_mu"])
    sigma = float(params["service_sigma"])
    rate = float(params["arrival_rate"][int(period)])

    fixed = fixed or {}
    t0 = float(t_start)
    t1 = float(t_stop)
    if t1 < t0:
        raise ValueError("t_stop must be >= t_start")

    # ---- service requirements: fixed list (in start order) or lognormal draws
    svc_fixed = fixed.get("service")
    svc_fixed = None if svc_fixed is None else [float(s) for s in svc_fixed]
    svc_used = 0

    def draw_service():
        nonlocal svc_used
        if svc_fixed is not None and svc_used < len(svc_fixed):
            s = svc_fixed[svc_used]
            svc_used += 1
            return s
        return float(rng.lognormal(mu, sigma))

    # ---- initial state (just before any event at t0)
    ids_in = state.get("ids") or {}
    q_in = list(state.get("queue") or [])
    q_ids = ids_in.get("queue")
    if q_ids is None:
        q_ids = [-(i + 1) for i in range(len(q_in))]
    s_ids = ids_in.get("servers")
    if s_ids is None:
        s_ids = [-100, -101]

    queue = [{"cid": cid, "arr": float(a)} for a, cid in zip(q_in, q_ids)]

    servers = [None, None]
    spans_s2 = []  # (start, end) of every service on Server 2, for y2
    state_servers = state.get("servers") or [None, None]
    for k in range(2):
        s = state_servers[k]
        if s is None:
            continue
        e = float(s["elapsed"])
        if e < 0.0:
            raise ValueError("negative elapsed service in input state")
        total = s.get("total")
        if total is None:
            total = _residual_total(e, mu, sigma, rng)
        else:
            total = float(total)
            if total < e:
                raise ValueError("input state has total < elapsed")
        start = t0 - e
        end = t0 + (total - e)   # remaining service = total - elapsed
        servers[k] = {"cid": s_ids[k], "arr": float(s["arr"]),
                      "start": start, "end": end, "total": total}
        if k == 1:
            spans_s2.append((start, end))

    # ---- arrival source
    def fixed_arrivals():
        times = [float(a) for a in fixed["arrivals"]]
        for cid in sorted(range(len(times)), key=lambda i: (times[i], i)):
            a = times[cid]
            if a < t0:
                continue          # already in the state
            if a >= t1:
                return
            yield a, cid

    def poisson_arrivals():
        if rate <= 0.0:
            return
        t = t0
        k = 0
        while True:
            t += float(rng.exponential(1.0 / rate))
            if t >= t1:
                return
            yield t, k
            k += 1

    if fixed.get("arrivals") is not None:
        arrivals = fixed_arrivals()
    else:
        arrivals = poisson_arrivals()
    nxt = next(arrivals, None)

    # ---- event bookkeeping
    events = [] if record else None
    n_balk = 0
    dep_sum = 0.0
    dep_count = 0

    def log(time, ev, cid, server):
        if events is not None:
            events.append((float(time), ev, cid, server))

    def start_service(t, k, cust):
        s = draw_service()
        servers[k] = {"cid": cust["cid"], "arr": cust["arr"],
                      "start": t, "end": t + s, "total": s}
        if k == 1:
            spans_s2.append((t, t + s))
        log(t, "start", cust["cid"], k + 1)

    def server1_rule(t):
        # Server 1: if idle and queue not empty, start the head of the queue.
        if servers[0] is None and queue:
            start_service(t, 0, queue.pop(0))

    def server2_rule(t):
        # Server 2: if idle and at least 3 waiting, start the head of the queue.
        if servers[1] is None and len(queue) >= S2_QUEUE_THRESHOLD:
            start_service(t, 1, queue.pop(0))

    # ---- main event loop
    INF = math.inf
    while True:
        t_comp = INF
        for srv in servers:
            if srv is not None and srv["end"] < t_comp:
                t_comp = srv["end"]
        t_arr = nxt[0] if nxt is not None else INF
        t = min(t_comp, t_arr)
        if t == INF or t >= t1:
            break

        # 1) service completions at t (Server 1 first, then Server 2)
        if t_comp == t:
            for k in (0, 1):
                srv = servers[k]
                if srv is not None and srv["end"] == t:
                    log(t, "depart", srv["cid"], k + 1)
                    dep_sum += t - srv["arr"]
                    dep_count += 1
                    servers[k] = None
                    server1_rule(t)
                    if k == 1:
                        server2_rule(t)

        # 2) arrivals at t
        while nxt is not None and nxt[0] == t:
            a, cid = nxt
            n_in_system = len(queue) + sum(1 for s in servers if s is not None)
            if n_in_system >= CAPACITY:
                n_balk += 1
                log(t, "balk", cid, None)
            else:
                log(t, "arrive", cid, None)
                queue.append({"cid": cid, "arr": a})
                server1_rule(t)
                server2_rule(t)
            nxt = next(arrivals, None)

    # ---- outputs over [t0, t1)
    y1 = dep_sum / dep_count if dep_count > 0 else math.nan
    window = t1 - t0
    busy2 = 0.0
    for a, b in spans_s2:
        overlap = min(b, t1) - max(a, t0)
        if overlap > 0.0:
            busy2 += overlap
    y2 = busy2 / window if window > 0.0 else math.nan

    result = {"y": (y1, y2), "n_balk": n_balk}
    if record:
        result["events"] = events
        result["state"] = {
            "queue": [c["arr"] for c in queue],
            "servers": [None if s is None else
                        {"arr": s["arr"], "elapsed": t1 - s["start"], "total": s["total"]}
                        for s in servers],
            "ids": {"queue": [c["cid"] for c in queue],
                    "servers": [None if s is None else s["cid"] for s in servers]},
        }
    return result
