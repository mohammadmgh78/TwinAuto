"""Discrete-event simulator of the three-agent call centre (Premium / Standard).

Implements the System description in CLAUDE.md:
  * 3 agents, one queue with no limit, non-preemptive service.
  * Call at a free agent starts at once with the lowest-numbered free agent;
    otherwise the customer joins the back of the queue.
  * Freed agent takes, in order: (1) the longest-waiting Standard if it has waited
    >= 5 min; (2) the longest-waiting Standard if it has waited >= 2 min and a
    Standard hung up in the last 10 min (today's record + simulated run);
    (3) the longest-waiting Premium; (4) the longest-waiting Standard.
  * Hang-up at arrival + patience while still waiting.
  * Event order at equal times: (a) completions, (b) hang-ups, (c) calls
    (Premium before Standard).
  * Input models (parameters in sim/params.json, from fit.py): Poisson arrivals
    with one rate per period and type; Weibull patience, one distribution per type
    (Premium, Standard); lognormal service.
"""

import json
import math
import os

import numpy as np
from scipy.stats import truncnorm

_HERE = os.path.dirname(os.path.abspath(__file__))
_PARAMS_PATH = os.path.join(_HERE, "params.json")
with open(_PARAMS_PATH, encoding="utf-8") as _f:
    _DEFAULT_PARAMS = json.load(_f)

_NAN = float("nan")
_INF = float("inf")
_TAKE_S_AFTER_5_MIN = 5.0
_TAKE_S_AFTER_2_MIN = 2.0


# ---------------------------------------------------------------- input models

def _patience_draw(rng, prm, cls):
    """Unconditional Weibull patience (minutes) of a customer of type cls."""
    pat = prm["patience"][cls]
    return float(pat["scale"] * rng.weibull(pat["shape"]))


def _patience_draw_given_waited(rng, prm, cls, w):
    """Weibull patience of type cls conditioned on exceeding waiting time w.

    Survival S(x) = exp(-(x/lam)^k). Solve S(p)/S(w) = U for p:
      p = lam * ((w/lam)^k - ln U)^(1/k),  U ~ Uniform(0, 1].
    """
    pat = prm["patience"][cls]
    k = pat["shape"]
    lam = pat["scale"]
    w = max(float(w), 0.0)
    u = 1.0 - rng.random()  # in (0, 1]
    return float(lam * ((w / lam) ** k - math.log(u)) ** (1.0 / k))


def _service_draw(rng, prm):
    """Unconditional lognormal service requirement (minutes)."""
    sv = prm["service"]
    return float(rng.lognormal(sv["mu"], sv["sigma"]))


def _service_draw_given_elapsed(rng, prm, e):
    """Lognormal requirement X conditioned on X > e.

    With X = exp(mu + sigma Z), X > e  <=>  Z > a, a = (ln e - mu)/sigma.
    Z is drawn from the standard normal truncated to (a, inf) by inverse CDF.
    """
    if e <= 0.0:
        return _service_draw(rng, prm)
    sv = prm["service"]
    mu, sigma = sv["mu"], sv["sigma"]
    a = (math.log(e) - mu) / sigma
    z = float(truncnorm.ppf(rng.random(), a, np.inf))
    if not math.isfinite(z):
        raise RuntimeError("truncated normal inverse CDF failed (elapsed=%r)" % e)
    return float(math.exp(mu + sigma * z))


def _poisson_times(rng, rate, t0, t1):
    """Homogeneous Poisson arrival times in [t0, t1) with rate per minute."""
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


# ------------------------------------------------------------------ simulator

def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it.

    Returns {'y': (y1, y2, y3, y4)}, plus 'events' and 'state' when record=True.
    See CLAUDE.md, Interface, for the meaning of every argument.
    """
    prm = _DEFAULT_PARAMS if params is None else params
    fixed = fixed or {}
    t0 = float(t_start)
    t1 = float(t_stop)
    period = int(period)

    fixed_arr = {"P": fixed.get("arrivals_premium"), "S": fixed.get("arrivals_standard")}
    fixed_service = fixed.get("service")
    fixed_pat = fixed.get("patience")
    both_arrivals_fixed = fixed_arr["P"] is not None and fixed_arr["S"] is not None

    # ---- initial state -------------------------------------------------------
    q_in = state.get("queue", [])
    s_in = state.get("servers", [None, None, None])
    ids_in = state.get("ids")
    if ids_in is None:
        q_ids = [-(i + 1) for i in range(len(q_in))]
        s_ids = [(-100 - i) if s_in[i] is not None else None for i in range(3)]
    else:
        q_ids = list(ids_in["queue"])
        s_ids = list(ids_in["servers"])

    queue = []  # waiting customers, in order of arrival
    for i, c in enumerate(q_in):
        arr = float(c["arr"])
        cust = {"id": q_ids[i], "arr": arr, "cls": c["cls"]}
        if fixed_pat is not None:
            p = c.get("patience")
            cust["hang"] = _INF if p is None else arr + float(p)
        else:
            p = _patience_draw_given_waited(rng, prm, c["cls"], t0 - arr)
            cust["hang"] = arr + p
        queue.append(cust)

    agents = [None, None, None]  # each: {'id','arr','cls','start','total','end'}
    for i in range(3):
        s = s_in[i]
        if s is None:
            continue
        e = float(s["elapsed"])
        if s.get("total") is not None:
            total = float(s["total"])
        else:
            total = _service_draw_given_elapsed(rng, prm, e)
        agents[i] = {
            "id": s_ids[i],
            "arr": float(s["arr"]),
            "cls": s["cls"],
            "start": t0 - e,
            "total": total,
            "end": t0 + (total - e),
        }

    # ---- arrivals in [t0, t1) --------------------------------------------------
    per_type_times = {}
    nskip = {}
    for T in ("P", "S"):
        if fixed_arr[T] is not None:
            full = sorted(float(x) for x in fixed_arr[T])
            nskip[T] = sum(1 for x in full if x < t0)
            per_type_times[T] = [x for x in full if t0 <= x < t1]
        else:
            # Arrivals before t0 are already in the state (today's record).
            today = state.get("today") or {}
            nskip[T] = sum(1 for (tm, ty) in today.get("arrivals", [])
                           if ty == T and 0.0 <= float(tm) < t0)
            per_type_times[T] = _poisson_times(rng, prm["arrival_rate"][T][period], t0, t1)

    # Full-period positions (ids) when both arrival lists are fixed.
    full_pos = {}
    if both_arrivals_fixed:
        merged_full = []
        for T in ("P", "S"):
            for j, x in enumerate(sorted(float(v) for v in fixed_arr[T])):
                merged_full.append((x, 0 if T == "P" else 1, T, j))
        merged_full.sort()
        for pos, (_, _, T, j) in enumerate(merged_full):
            full_pos[(T, j)] = pos

    window_arrivals = []  # dicts: time, cls, id, pat
    for T in ("P", "S"):
        for k, x in enumerate(per_type_times[T]):
            j = nskip[T] + k  # index in the whole-period list of this type
            if fixed_pat is not None:
                lst = fixed_pat.get(T)
                if lst is not None and j < len(lst):
                    pv = lst[j]
                    pat = None if pv is None else float(pv)
                else:
                    pat = _patience_draw(rng, prm, T)
            else:
                pat = _patience_draw(rng, prm, T)
            window_arrivals.append({"time": x, "cls": T, "k": k, "j": j, "pat": pat})
    window_arrivals.sort(key=lambda a: (a["time"], 0 if a["cls"] == "P" else 1))
    for n, a in enumerate(window_arrivals):
        if both_arrivals_fixed:
            a["id"] = full_pos[(a["cls"], a["j"])]
        else:
            a["id"] = n

    # ---- event loop ------------------------------------------------------------
    events = []
    starts = []   # (cls, wait)
    hangs = []    # (cls, wait), hang-ups in the window
    # Hang-up log for rule 1: hang-ups already recorded today (times relative
    # to the period start, possibly negative), plus simulated hang-ups.
    hang_log = [(float(h[0]), h[1]) for h in (state.get("today") or {}).get("hangups", [])]
    svc_pos = [0]

    def draw_service():
        if fixed_service is not None and svc_pos[0] < len(fixed_service):
            v = float(fixed_service[svc_pos[0]])
            svc_pos[0] += 1
            return v
        return _service_draw(rng, prm)

    def begin_service(cust, agent_idx, t):
        wait = t - cust["arr"]
        events.append((t, "start", cust["id"], agent_idx + 1, cust["cls"]))
        starts.append((cust["cls"], wait))
        S = draw_service()
        agents[agent_idx] = {
            "id": cust["id"], "arr": cust["arr"], "cls": cust["cls"],
            "start": t, "total": S, "end": t + S,
        }

    ai = 0
    while True:
        # Collect next event; key = (time, category, sub1, sub2)
        # category: 0 completion, 1 hang-up, 2 call.
        best = None
        for i in range(3):
            a = agents[i]
            if a is not None:
                key = (max(a["end"], t0), 0, i, 0, "depart", i)
                if best is None or key[:4] < best[:4]:
                    best = key
        for qi, c in enumerate(queue):
            if c["hang"] < _INF:
                key = (max(c["hang"], t0), 1, qi, 0, "hang", qi)
                if best is None or key[:4] < best[:4]:
                    best = key
        if ai < len(window_arrivals):
            a = window_arrivals[ai]
            key = (a["time"], 2, 0 if a["cls"] == "P" else 1, ai, "call", ai)
            if best is None or key[:4] < best[:4]:
                best = key
        if best is None or best[0] >= t1:
            break

        t = best[0]
        kind = best[4]
        if kind == "depart":
            i = best[5]
            a = agents[i]
            agents[i] = None
            events.append((t, "depart", a["id"], i + 1, a["cls"]))
            if queue:
                first_S = next((j for j, c in enumerate(queue) if c["cls"] == "S"), None)
                first_P = next((j for j, c in enumerate(queue) if c["cls"] == "P"), None)
                # Rule 1: longest-waiting S has waited >= 5 min -> take it.
                # Rule 2: longest-waiting S has waited >= 2 min AND a Standard
                # hung up in (t - 10, t]; a hang-up exactly 10 min ago does not count.
                s_hung_recently = any(
                    ty == "S" and (t - 10.0) < tm <= t for (tm, ty) in hang_log)
                s_waited = (t - queue[first_S]["arr"]) if first_S is not None else None
                if first_S is not None and s_waited >= _TAKE_S_AFTER_5_MIN:
                    j = first_S
                elif first_S is not None and s_waited >= _TAKE_S_AFTER_2_MIN and s_hung_recently:
                    j = first_S
                elif first_P is not None:
                    j = first_P
                else:
                    j = first_S
                cust = queue.pop(j)
                begin_service(cust, i, t)
        elif kind == "hang":
            qi = best[5]
            cust = queue.pop(qi)
            events.append((t, "hangup", cust["id"], None, cust["cls"]))
            hangs.append((cust["cls"], t - cust["arr"]))
            hang_log.append((t, cust["cls"]))
        else:  # call
            a = window_arrivals[ai]
            ai += 1
            events.append((t, "arrive", a["id"], None, a["cls"]))
            cust = {"id": a["id"], "arr": t, "cls": a["cls"],
                    "hang": (_INF if a["pat"] is None else t + a["pat"])}
            free = next((i for i in range(3) if agents[i] is None), None)
            if free is not None:
                begin_service(cust, free, t)
            else:
                queue.append(cust)

    # ---- outputs ------------------------------------------------------------
    def mean_wait(cls):
        w = [wt for (c, wt) in starts if c == cls]
        return (sum(w) / len(w)) if w else _NAN

    def hang_share(cls):
        n_start = sum(1 for (c, _) in starts if c == cls)
        n_hang = sum(1 for (c, _) in hangs if c == cls)
        left = n_start + n_hang
        return (n_hang / left) if left else _NAN

    y = (mean_wait("P"), mean_wait("S"), hang_share("P"), hang_share("S"))
    out = {"y": y}

    if record:
        out["events"] = events
        out["state"] = {
            "queue": [{"arr": c["arr"], "cls": c["cls"]} for c in queue],
            "servers": [
                None if a is None else
                {"arr": a["arr"], "cls": a["cls"], "elapsed": t1 - a["start"], "total": a["total"]}
                for a in agents
            ],
            "ids": {
                "queue": [c["id"] for c in queue],
                "servers": [None if a is None else a["id"] for a in agents],
            },
        }
    return out
