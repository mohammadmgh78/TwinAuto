"""Discrete-event simulator of the help desk (CLAUDE.md, System description).

Entry point: simulate_period(state, period, fixed, rng, params=None,
                             t_start=0.0, t_stop=30.0, record=False)

Times are minutes from the start of the period unless stated otherwise.
Agents are indexed 0, 1, 2 internally and are Agent 1, 2, 3 in the description.

Agent 3 on the phones: it is either busy, or free on the phones with a time-out
deadline t_c + 10 (t_c = its last completion). A free Agent 3 on the phones is
indistinguishable from one in the back office in the `servers` field, so it is
read from `today` (agents[2].last_completion) when the window starts.
"""

import json
import math
import os
from collections import deque

from scipy.special import ndtr, ndtri

PERIOD_LEN = 30.0
N_PERIODS = 16
TIMEOUT = 10.0  # minutes Agent 3 waits free on the phones before going back
INF = math.inf

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")

# Loaded once at import. None if params.json has not been written yet (run fit.py).
if os.path.exists(_PARAMS_PATH):
    with open(_PARAMS_PATH, encoding="utf-8") as _f:
        _DEFAULT_PARAMS = json.load(_f)
else:
    _DEFAULT_PARAMS = None


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True.
    """
    if params is None:
        if _DEFAULT_PARAMS is None:
            raise RuntimeError("sim/params.json not found; run fit.py first")
        params = _DEFAULT_PARAMS

    rates = [float(x) for x in params["arrival_rate"]]
    sigma = float(params["service_sigma"])
    # Lognormal mean of the log service time, by agent index (0 = Agent 1, 1 = Agent 2, 2 = Agent 3).
    mus = [float(params["service_mu_12"]), float(params["service_mu_12"]),
           float(params["service_mu_3"])]

    period = int(period)
    t_start = float(t_start)
    t_stop = float(t_stop)
    window = t_stop - t_start

    fixed = fixed or {}
    fixed_arr = fixed.get("arrivals")
    fixed_svc = fixed.get("service")

    # ---- service requirements -------------------------------------------
    def lognormal_cdf(e, mu):
        if e <= 0.0:
            return 0.0
        return float(ndtr((math.log(e) - mu) / sigma))

    svc_lists = {0: [], 1: [], 2: []}
    if fixed_svc:
        for k in ("1", "2", "3"):
            svc_lists[int(k) - 1] = [float(x) for x in fixed_svc.get(k, []) or []]
    svc_ptr = [0, 0, 0]

    def next_service(i):
        """Service requirement for a call that agent i (0-based) starts now."""
        lst = svc_lists[i]
        if svc_ptr[i] < len(lst):
            v = lst[svc_ptr[i]]
            svc_ptr[i] += 1
            return v
        return float(rng.lognormal(mus[i], sigma))

    # ---- arrivals ---------------------------------------------------------
    def draw_next_arrival(t):
        """Next simulated arrival after t, piecewise-constant rate by 30-min
        segment. Returns INF if no arrival before t_stop can occur."""
        while True:
            k = math.floor(t / PERIOD_LEN)
            p = period + k
            seg_end = (k + 1) * PERIOD_LEN
            lam = rates[p] if 0 <= p < N_PERIODS else 0.0
            x = t + rng.exponential(1.0 / lam) if lam > 0 else INF
            if x < seg_end:
                return x
            if seg_end >= t_stop:
                return INF
            t = seg_end

    if fixed_arr is not None:
        arr_times = sorted(float(x) for x in fixed_arr)
        arr_ptr = 0
        while arr_ptr < len(arr_times) and arr_times[arr_ptr] < t_start:
            arr_ptr += 1
        next_arr = arr_times[arr_ptr] if arr_ptr < len(arr_times) else INF
        next_id = None
    else:
        arr_times = None
        arr_ptr = None
        next_arr = draw_next_arrival(t_start)
        next_id = 0

    # ---- initial state ----------------------------------------------------
    queue_in = state.get("queue", []) or []
    servers_in = list(state.get("servers", [None, None, None]))
    ids_in = state.get("ids")
    if ids_in:
        q_ids = list(ids_in["queue"])
        s_ids = list(ids_in["servers"])
    else:
        q_ids = [-(i + 1) for i in range(len(queue_in))]
        s_ids = [(-100 - i) if servers_in[i] is not None else None for i in range(3)]

    queue = deque()
    for i, c in enumerate(queue_in):
        queue.append({"id": q_ids[i], "arr": float(c["arr"])})

    # busy[i] is None when agent i is free (on the phones) or not on the phones.
    busy = [None, None, None]
    for i in range(3):
        s = servers_in[i]
        if s is None:
            continue
        arr = float(s["arr"])
        e = float(s["elapsed"])
        total = s.get("total")
        if total is None:
            # Inverse transform: total ~ lognormal of this agent, conditioned on > e.
            mu_i = mus[i]
            u = rng.uniform(lognormal_cdf(e, mu_i), 1.0)
            total = math.exp(mu_i + sigma * float(ndtri(u)))
        total = float(total)
        svc_start = t_start - e
        end = max(svc_start + total, t_start)  # a call with no time left ends now
        busy[i] = {"id": s_ids[i], "arr": arr, "svc_start": svc_start,
                   "end": end, "total": total}

    # Agent 3 on the phones: busy, or free with a time-out deadline. Read from
    # today: last completion of Agent 3 (if any). A free Agent 3 that has not yet
    # timed out (last_completion + 10 >= t_start) is on the phones; otherwise it
    # is in the back office. Agent 3 can only be idle on the phones after a
    # completion, so a None last_completion means the back office.
    on_phones = [True, True, False]
    timeout_at = [None, None, None]  # deadline while Agent 3 is free on the phones
    if busy[2] is not None:
        on_phones[2] = True
    else:
        on_phones[2] = False
        today = state.get("today")
        lc = None
        if today and today.get("agents"):
            lc = today["agents"][2].get("last_completion")
        if lc is not None and lc + TIMEOUT >= t_start:
            on_phones[2] = True
            timeout_at[2] = lc + TIMEOUT

    # ---- simulation ------------------------------------------------------
    events = [] if record else None
    starts = []  # (time, agent 1..3, wait)
    area = 0.0   # integral of queue length over [t_start, t_stop)
    last_t = t_start

    def rec(t, ev, c, a):
        if record:
            events.append((t, ev, c, a))

    def begin_service(i, caller, t):
        """Caller starts service with agent i (0-based) at time t."""
        S = next_service(i)
        busy[i] = {"id": caller["id"], "arr": caller["arr"], "svc_start": t,
                   "end": t + S, "total": S}
        timeout_at[i] = None  # an Agent 3 that is serving is not timing out
        wait = t - caller["arr"]
        starts.append((t, i + 1, wait))
        rec(t, "start", caller["id"], i + 1)

    while True:
        # Candidate events: (time, class, agent). Class 0 = completion or time-out,
        # class 1 = arrival; so completions/time-outs go first at equal times, and
        # among them by agent number.
        best = (next_arr, 1, 0, "a")
        for i in range(3):
            if busy[i] is not None:
                cand = (busy[i]["end"], 0, i, "c")
                if cand < best:
                    best = cand
            if timeout_at[i] is not None:
                cand = (timeout_at[i], 0, i, "t")
                if cand < best:
                    best = cand

        t, _, idx, kind = best
        if t == INF or t >= t_stop:
            break

        area += len(queue) * (t - last_t)
        last_t = t

        if kind == "c":
            i = idx
            call = busy[i]
            busy[i] = None
            rec(t, "depart", call["id"], i + 1)
            if queue:
                begin_service(i, queue.popleft(), t)
            elif i == 2:
                # Agent 3 stays on the phones as a free agent; time-out starts now.
                timeout_at[2] = t + TIMEOUT
            # Agents 1 and 2 stay free on the phones.
        elif kind == "t":
            i = idx  # only Agent 3 has a time-out
            timeout_at[i] = None
            on_phones[i] = False  # back to the back office
        else:
            if fixed_arr is not None:
                cid = arr_ptr
                arr_ptr += 1
                next_arr = arr_times[arr_ptr] if arr_ptr < len(arr_times) else INF
            else:
                cid = next_id
                next_id += 1
                next_arr = draw_next_arrival(t)

            rec(t, "arrive", cid, None)

            free = None
            for i in range(3):
                if on_phones[i] and busy[i] is None:
                    free = i
                    break
            if free is not None:
                begin_service(free, {"id": cid, "arr": t}, t)
            else:
                queue.append({"id": cid, "arr": t})
                if (not on_phones[2]) and len(queue) >= 4:
                    on_phones[2] = True
                    begin_service(2, queue.popleft(), t)

    area += len(queue) * (t_stop - last_t)

    # ---- outputs ----------------------------------------------------------
    n = len(starts)
    if n == 0:
        y1 = y2 = y3 = float("nan")
    else:
        y1 = sum(w for _, _, w in starts) / n
        y2 = sum(1 for _, a, _ in starts if a == 3) / n
        y3 = sum(1 for _, _, w in starts if w > 2.0) / n
    y4 = area / window if window > 0 else float("nan")

    out = {"y": (y1, y2, y3, y4)}

    if record:
        out["events"] = events
        servers_out = []
        s_ids_out = []
        for i in range(3):
            b = busy[i]
            if b is None:
                servers_out.append(None)
                s_ids_out.append(None)
            else:
                servers_out.append({"arr": b["arr"], "elapsed": t_stop - b["svc_start"],
                                    "total": b["total"]})
                s_ids_out.append(b["id"])
        out["state"] = {
            "queue": [{"arr": c["arr"]} for c in queue],
            "servers": servers_out,
            "ids": {"queue": [c["id"] for c in queue], "servers": s_ids_out},
        }
    return out
