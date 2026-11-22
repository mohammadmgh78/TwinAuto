"""Discrete-event simulation of one 30-minute period of the call center.

Three agents, one queue, two classes (P = Premium, S = Standard), non-preemptive
lognormal service. Dispatch rule when an agent frees (lowest-numbered free first):
  1. longest-waiting Standard if its wait >= current threshold,
  2. else longest-waiting Premium,
  3. else longest-waiting Standard,
with current threshold = max(1, theta - 0.5 * #Standard waiting).
theta ~ Uniform(3, 7) per day, unobserved; drawn once per simulate_period call
unless params contains a 'theta_fixed' value.
"""
import heapq
import json
import math
import os

import numpy as np
from scipy.special import ndtr, ndtri

_HERE = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_PARAMS = None
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None


def _sample_service(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _sample_residual(rng, mu, sigma, elapsed):
    """Remaining service time of a lognormal service already in progress for `elapsed`."""
    if elapsed <= 0:
        return _sample_service(rng, mu, sigma)
    z0 = (math.log(elapsed) - mu) / sigma
    p0 = float(ndtr(z0))
    u = p0 + (1.0 - p0) * rng.random()
    if u >= 1.0 - 1e-15:
        # extreme tail: fall back to a tiny residual beyond elapsed
        total = elapsed * (1.0 + 1e-9)
    else:
        total = math.exp(mu + sigma * float(ndtri(u)))
    return max(total - elapsed, 0.0)


def _poisson_arrivals(rng, rate, length):
    if rate <= 0:
        return []
    n = rng.poisson(rate * length)
    return sorted(rng.uniform(0.0, length, size=n).tolist())


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("no params given and sim/params.json not found")
    fixed = fixed or {}

    T = float(params.get("period_length", 30.0))
    mu = float(params["service_lognormal"]["mu"])
    sigma = float(params["service_lognormal"]["sigma"])
    th = params.get("threshold", {})
    slope = float(th.get("slope_per_waiting_standard", 0.5))
    floor = float(th.get("floor", 1.0))
    if params.get("theta_fixed") is not None:
        theta = float(params["theta_fixed"])
    else:
        tp = params.get("theta", {"low": 3.0, "high": 7.0})
        theta = float(rng.uniform(tp["low"], tp["high"]))

    p = int(period)
    rates = params["arrival_rate_per_min"]

    # --- arrivals ---
    arr = {}
    for cls, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
        given = fixed.get(key)
        if given is not None:
            arr[cls] = sorted(float(a) for a in given)
        else:
            rate = float(rates[cls][p]) if p < len(rates[cls]) else 0.0
            arr[cls] = _poisson_arrivals(rng, rate, T)

    service_list = fixed.get("service")
    service_list = list(service_list) if service_list is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(service_list):
            s = float(service_list[svc_idx[0]])
            svc_idx[0] += 1
            return s
        return _sample_service(rng, mu, sigma)

    # --- initial state ---
    queue = [(float(c["arr"]), c["cls"]) for c in (state.get("queue") or [])]
    queue.sort(key=lambda x: x[0])  # arrival order
    servers = state.get("servers") or [None, None, None]
    n_srv = max(len(servers), int(params.get("n_servers", 3)))
    busy = [False] * n_srv
    events = []  # (time, seq, kind, data)
    seq = 0
    for i, s in enumerate(servers):
        if s is None:
            continue
        busy[i] = True
        elapsed = float(s.get("elapsed", 0.0) or 0.0)
        total = s.get("total")
        if total is not None:
            rem = max(float(total) - elapsed, 0.0)
        else:
            rem = _sample_residual(rng, mu, sigma, elapsed)
        events.append((rem, seq, 0, i)); seq += 1  # kind 0 = departure
    for cls in ("P", "S"):
        for a in arr[cls]:
            events.append((a, seq, 1, cls)); seq += 1  # kind 1 = arrival
    heapq.heapify(events)

    waits = {"P": [], "S": []}

    def choose(now):
        # queue holds customers in arrival order
        first_s = None
        first_p = None
        n_s = 0
        for k, (a, c) in enumerate(queue):
            if c == "S":
                n_s += 1
                if first_s is None:
                    first_s = k
            elif first_p is None:
                first_p = k
        if first_s is not None:
            thr = max(floor, theta - slope * n_s)
            if now - queue[first_s][0] >= thr:
                return first_s
        if first_p is not None:
            return first_p
        return first_s

    def start(now, i, k):
        nonlocal seq
        a, c = queue.pop(k)
        if now < T:
            waits[c].append(now - a)
        busy[i] = True
        heapq.heappush(events, (now + next_service(), seq, 0, i)); seq += 1

    def dispatch(now):
        while queue:
            free = [i for i in range(n_srv) if not busy[i]]
            if not free:
                break
            start(now, free[0], choose(now))

    dispatch(0.0)
    while events:
        t, _, kind, data = heapq.heappop(events)
        if t >= T:
            break
        if kind == 0:
            busy[data] = False
        else:
            queue.append((t, data))
        dispatch(t)

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
