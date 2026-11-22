"""Discrete-event simulator of one 30-minute period of the call center.

See fit.py for the model structure. All randomness comes from `rng`.
"""
import heapq
import json
import math
import os

import numpy as np
from scipy import stats

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(_HERE, "params.json")) as _f:
        _DEFAULT_PARAMS = json.load(_f)
except (OSError, ValueError):
    _DEFAULT_PARAMS = None

PERIOD_LEN = 30.0


def _arrivals(rate, rng, length):
    if rate <= 0:
        return []
    n = rng.poisson(rate * length)
    return sorted(rng.uniform(0.0, length, n).tolist())


def _service(svc, rng):
    return float(math.exp(svc["mu"] + svc["sigma"] * rng.standard_normal()))


def _remaining(svc, elapsed, rng):
    """Remaining service of a lognormal call that has already lasted `elapsed`."""
    if elapsed <= 0:
        return _service(svc, rng)
    mu, sg = svc["mu"], svc["sigma"]
    z0 = (math.log(elapsed) - mu) / sg
    # sample from the normal (in log scale) truncated to [z0, inf)
    sf0 = stats.norm.sf(z0)
    u = rng.uniform()
    if sf0 > 1e-12:
        z = stats.norm.isf(u * sf0)
    else:  # far tail: exponential approximation of the truncated normal
        z = z0 + rng.exponential(1.0 / max(z0, 1e-6))
    total = math.exp(mu + sg * z)
    return max(total - elapsed, 0.0)


def simulate_period(state, period, fixed, rng, params=None) -> dict:
    if params is None:
        params = _DEFAULT_PARAMS
    if params is None:
        raise RuntimeError("no parameters: run fit.py to create sim/params.json")
    fixed = fixed or {}
    L = float(params.get("period_length", PERIOD_LEN))
    svc = params["service"]
    pr = params["priority"]
    period = int(period)

    # --- priority threshold for this period (varies between days)
    c = float(pr["c"])
    if "T" in pr and pr["T"] is not None:
        T = float(pr["T"])
    else:
        T = float(pr["mu_T"] + pr["sd_T"] * rng.standard_normal())

    # --- arrivals
    arr = params["arrivals"]
    p_idx = min(max(period, 0), len(arr["rate_premium"]) - 1)
    aP = fixed.get("arrivals_premium")
    aS = fixed.get("arrivals_standard")
    if aP is None:
        aP = _arrivals(arr["rate_premium"][p_idx], rng, L)
    if aS is None:
        aS = _arrivals(arr["rate_standard"][p_idx], rng, L)

    fixed_service = list(fixed.get("service") or []) if fixed.get("service") is not None else []
    svc_idx = [0]

    def next_service():
        if svc_idx[0] < len(fixed_service):
            s = float(fixed_service[svc_idx[0]])
            svc_idx[0] += 1
            return s
        return _service(svc, rng)

    # --- state
    queueP = []  # arrival times (FIFO)
    queueS = []
    for cst in state.get("queue", []) or []:
        (queueP if cst["cls"] == "P" else queueS).append(float(cst["arr"]))
    queueP.sort()
    queueS.sort()

    servers = list(state.get("servers", [None, None, None]))
    n_srv = max(len(servers), int(params.get("n_servers", 3)))
    servers += [None] * (n_srv - len(servers))
    busy = [False] * n_srv
    ev = []  # (time, order, kind, data)
    seq = 0
    for i, s in enumerate(servers):
        if s is not None:
            busy[i] = True
            if s.get("total") is not None:
                rem = max(float(s["total"]) - float(s.get("elapsed", 0.0)), 0.0)
            else:
                rem = _remaining(svc, float(s.get("elapsed", 0.0)), rng)
            heapq.heappush(ev, (rem, 0, seq, i))
            seq += 1
    for t in aP:
        heapq.heappush(ev, (float(t), 1, seq, "P"))
        seq += 1
    for t in aS:
        heapq.heappush(ev, (float(t), 1, seq, "S"))
        seq += 1

    waits = {"P": [], "S": []}

    def start(i, t):
        """Free agent i picks a customer at time t (if any waiting)."""
        if queueP and queueS:
            ms = t - queueS[0]
            take_S = ms + c * len(queueS) > T
        elif queueS:
            take_S = True
        elif queueP:
            take_S = False
        else:
            return
        if take_S:
            a = queueS.pop(0)
            waits["S"].append(t - a)
        else:
            a = queueP.pop(0)
            waits["P"].append(t - a)
        busy[i] = True
        d = t + next_service()
        nonlocal seq
        heapq.heappush(ev, (d, 0, seq, i))
        seq += 1

    # customers waiting at time 0 with idle agents (should not normally occur)
    for i in range(n_srv):
        if not busy[i]:
            start(i, 0.0)

    while ev:
        t, kind, _, data = heapq.heappop(ev)
        if t >= L:
            break
        if kind == 0:  # departure from agent `data`
            busy[data] = False
            start(data, t)
        else:  # arrival of class `data`
            (queueP if data == "P" else queueS).append(t)
            for i in range(n_srv):
                if not busy[i]:
                    start(i, t)
                    break

    y1 = float(np.mean(waits["P"])) if waits["P"] else float("nan")
    y2 = float(np.mean(waits["S"])) if waits["S"] else float("nan")
    return {"y": (y1, y2)}
