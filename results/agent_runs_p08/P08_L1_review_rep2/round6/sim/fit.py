"""Estimate the input models of the call-centre simulator from history.

Input models (as named in the System description):
  * Arrivals: Poisson process, piecewise-constant rate per type and half-hour period.
    MLE of each rate = arrivals of that type in that period / total minutes observed.
  * Patience: Weibull, one shape and one scale per type (P and S), shared across all
    periods. Each type is fitted from that type's data only. Maximum likelihood with
    right-censoring:
      - a customer who hung up after wait w has patience exactly w;
      - a customer who started service after wait w > 0 has patience > w (censored);
      - a customer still waiting at the end of the day (day length 480 min)
        has patience > 480 - arrival (censored).
    Customers who started service with wait 0 carry no patience information.
  * Standard-first probabilities p_E, p_S, p_P: Bernoulli. A band decision is a start from
    the queue (wait > 0) at a time when a Premium customer is waiting and the longest-waiting
    Standard customer has waited at least 2 and less than 5 minutes. p_E = share of band
    decisions in periods 0-2 in which the Standard was taken. p_S (p_P) = share of band
    decisions in periods 3-15 whose previous queue customer was Standard (Premium) in which
    the Standard was taken. The queue at each decision is reconstructed from history
    (arrivals, starts, hang-ups), in processing order.
  * Service: lognormal (one log-mean, one log-sd), shared by both types, all agents
    and all periods. MLE from the service requirements of all customers who started.

Only `history.jsonl` is used. The event log is not read.
"""

import json
import os
import sys
from collections import defaultdict

import numpy as np
from scipy import optimize

PERIOD_MIN = 30.0
N_PERIODS = 16
DAY_LEN = PERIOD_MIN * N_PERIODS  # 480 minutes
MATCH_TOL = 1e-3  # minutes; history times are rounded to 1e-6
STD_PRIORITY_WAIT = 5.0   # rule 1 threshold (minutes)
STD_FIRST_MIN_WAIT = 2.0  # rule 2 lower threshold (minutes)


def _load_rows(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    rows.sort(key=lambda r: (r["day"], r["period"]))
    return rows


def _fit_arrivals(rows, n_days):
    counts = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    for r in rows:
        p = int(r["period"])
        counts["P"][p] += len(r["arrivals_premium"])
        counts["S"][p] += len(r["arrivals_standard"])
    minutes = n_days * PERIOD_MIN
    return {k: [float(x) for x in v / minutes] for k, v in counts.items()}


def _reconstruct_customers(rows):
    """Match every recorded outcome (start or hang-up) to its arrival.

    Returns:
      customers: day -> list of {'arr', 'cls', 'out'}; out is None if the customer was
                 still waiting at day end, else (kind, wait, key) with kind 'start' or
                 'hang' and key the processing order key of the outcome.
      decisions: day -> list of (T, taken_cls, key, wait) for starts from the queue.
      n_unmatched: outcomes that matched no arrival (should be 0).
    Processing order key: (time, 0 for start / -1 for hang-up, sequence). Hang-ups at an
    instant are processed before departures, and starts in recorded order.
    """
    arr = defaultdict(list)   # (day, typ) -> absolute arrival times
    outs = defaultdict(list)  # (day, typ) -> (abs_arrival_est, kind, wait, T, key)
    seq = 0
    for r in rows:
        d = r["day"]
        off = PERIOD_MIN * int(r["period"])
        for typ, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
            arr[(d, typ)].extend(off + float(t) for t in r[key])
        for time, typ, _agent, wait in r["starts"]:
            T = off + float(time)
            w = float(wait)
            outs[(d, typ)].append((T - w, "start", w, T, (T, 0, seq), int(r["period"])))
            seq += 1
        for time, typ, wait in r["hangups"]:
            T = off + float(time)
            w = float(wait)
            outs[(d, typ)].append((T - w, "hang", w, T, (T, -1, seq), int(r["period"])))
            seq += 1

    customers = defaultdict(list)
    decisions = defaultdict(list)
    n_unmatched = 0
    for key, times in arr.items():
        d, typ = key
        order = np.argsort(np.asarray(times, dtype=float))
        A = np.asarray(times, dtype=float)[order]
        out_of = [None] * len(A)
        for x, kind, w, T, okey, per in outs.get(key, []):
            if len(A) == 0:
                n_unmatched += 1
                continue
            idx = int(np.searchsorted(A, x))
            cands = [i for i in (idx - 1, idx) if 0 <= i < len(A) and out_of[i] is None]
            if not cands:
                n_unmatched += 1
                continue
            best = min(cands, key=lambda i: abs(A[i] - x))
            if abs(A[best] - x) > MATCH_TOL:
                n_unmatched += 1
                continue
            out_of[best] = (kind, w, okey)
            if kind == "start" and w > 0:
                decisions[d].append((T, typ, okey, w, per))
        for a, o in zip(A, out_of):
            customers[d].append({"arr": float(a), "cls": typ, "out": o})
    return customers, decisions, n_unmatched


def _patience_observations(customers):
    """Return ({type: exact hang-up waits}, {type: right-censored bounds}, diagnostics)."""
    exact = {"P": [], "S": []}
    censored = {"P": [], "S": []}
    n_unresolved = 0
    for d, custs in customers.items():
        for c in custs:
            typ = c["cls"]
            if c["out"] is None:
                n_unresolved += 1
                if DAY_LEN - c["arr"] > 0:
                    censored[typ].append(DAY_LEN - c["arr"])
                continue
            kind, w, _key = c["out"]
            if w <= 0:
                continue  # served at once: no information about patience
            if kind == "hang":
                exact[typ].append(w)
            else:
                censored[typ].append(w)
    diag = {
        "patience_exact": {t: len(v) for t, v in exact.items()},
        "patience_censored": {t: len(v) for t, v in censored.items()},
        "unresolved_at_day_end": n_unresolved,
    }
    exact = {t: np.asarray(v, float) for t, v in exact.items()}
    censored = {t: np.asarray(v, float) for t, v in censored.items()}
    return exact, censored, diag


def _fit_weibull(exact, censored):
    """MLE of Weibull(shape k, scale lam) with right-censoring."""

    def neg_loglik(theta):
        k = np.exp(theta[0])
        lam = np.exp(theta[1])
        ll = 0.0
        if exact.size:
            ll += np.sum(np.log(k) - np.log(lam) + (k - 1.0) * (np.log(exact) - np.log(lam))
                         - (exact / lam) ** k)
        if censored.size:
            ll += -np.sum((censored / lam) ** k)
        if not np.isfinite(ll):
            return 1e30
        return -ll

    start_scale = float(exact.mean()) if exact.size else float(censored.mean())
    x0 = np.array([np.log(1.0), np.log(max(start_scale, 1e-3))])
    res = optimize.minimize(neg_loglik, x0, method="Nelder-Mead",
                            options={"xatol": 1e-9, "fatol": 1e-10, "maxiter": 20000})
    k, lam = float(np.exp(res.x[0])), float(np.exp(res.x[1]))
    return k, lam, bool(res.success)


def _fit_standard_first(customers, decisions):
    """Bernoulli probabilities p_E, p_S, p_P.

    Band decisions: a Premium customer is waiting and the longest-waiting Standard
    customer has waited in [2, 5) minutes. Periods 0-2 form group 'E'. In periods 3-15
    each decision is classified by the previous queue customer of the day (the previous
    entry in the day's decision list, which holds every queue start; 'P' if none).
    p_group = share of decisions in the group in which the Standard customer was taken.
    """
    # counts keyed by group: 'E' (periods 0-2), 'S' / 'P' (periods 3-15, previous queue class)
    n_dec = {"E": 0, "S": 0, "P": 0}
    n_std = {"E": 0, "S": 0, "P": 0}
    for d, decs in decisions.items():
        custs = customers[d]
        prev_cls = "P"  # no earlier queue customer today -> treated as Premium
        for T, taken, okey, _w, per in decs:
            # queue just before this decision: arrived before T, not yet removed
            queue = [c for c in custs
                     if c["arr"] < T and (c["out"] is None or c["out"][2] >= okey)]
            has_p = any(c["cls"] == "P" for c in queue)
            s_arrs = [c["arr"] for c in queue if c["cls"] == "S"]
            if has_p and s_arrs:
                wait_s = T - min(s_arrs)
                if STD_FIRST_MIN_WAIT <= wait_s < STD_PRIORITY_WAIT:
                    group = "E" if per <= 2 else prev_cls
                    n_dec[group] += 1
                    n_std[group] += (taken == "S")
            prev_cls = taken  # this queue start is the previous queue customer for the next
    for g in ("E", "S", "P"):
        if n_dec[g] == 0:
            raise ValueError(f"no band decisions in group {g}; p_{g} is not estimable")
    return {"family": "bernoulli",
            "p_E": n_std["E"] / n_dec["E"],
            "p_S": n_std["S"] / n_dec["S"], "p_P": n_std["P"] / n_dec["P"],
            "n_decisions_E": n_dec["E"], "n_standard_taken_E": n_std["E"],
            "n_decisions_prev_S": n_dec["S"], "n_standard_taken_prev_S": n_std["S"],
            "n_decisions_prev_P": n_dec["P"], "n_standard_taken_prev_P": n_std["P"]}


def _fit_service(rows):
    s = np.concatenate([np.asarray(r["service"], float) for r in rows])
    s = s[s > 0]
    logs = np.log(s)
    return float(logs.mean()), float(logs.std(ddof=0))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _load_rows(data_dir)
    n_days = len({r["day"] for r in rows})

    arrival_rate = _fit_arrivals(rows, n_days)
    customers, decisions, n_unmatched = _reconstruct_customers(rows)
    exact, censored, diag = _patience_observations(customers)
    patience = {}
    ok = {}
    for typ in ("P", "S"):
        shape, scale, success = _fit_weibull(exact[typ], censored[typ])
        patience[typ] = {"family": "weibull", "shape": shape, "scale": scale}
        ok[typ] = success
    standard_first = _fit_standard_first(customers, decisions)
    log_mean, log_sd = _fit_service(rows)

    return {
        "period_minutes": PERIOD_MIN,
        "n_periods": N_PERIODS,
        "arrival_rate": arrival_rate,  # customers per minute, index = period of day
        "patience": patience,          # per type: {"P": {...}, "S": {...}}
        "standard_first": standard_first,  # rule 2 probability p
        "service": {"family": "lognormal", "log_mean": log_mean, "log_sd": log_sd},
        "fit_info": {
            "days": n_days,
            "patience_optimizer_success": ok,
            "unmatched_outcomes": n_unmatched,
            **diag,
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
