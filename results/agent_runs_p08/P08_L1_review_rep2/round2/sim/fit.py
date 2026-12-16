"""Estimate the input models of the call-centre simulator from history.

Input models (as named in the System description):
  * Arrivals: Poisson process, piecewise-constant rate per type and half-hour period.
    MLE of each rate = arrivals of that type in that period / total minutes observed.
  * Patience: Weibull (one shape, one scale per type; shared across all periods).
    Each type is fitted from that type's data only. Maximum likelihood with
    right-censoring:
      - a customer who hung up after wait w has patience exactly w;
      - a customer who started service after wait w > 0 has patience > w (censored);
      - a customer still waiting at the end of the day (day length 480 min)
        has patience > 480 - arrival (censored).
    Customers who started service with wait 0 carry no patience information.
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


def _load_rows(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _fit_arrivals(rows, n_days):
    counts = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    for r in rows:
        p = int(r["period"])
        counts["P"][p] += len(r["arrivals_premium"])
        counts["S"][p] += len(r["arrivals_standard"])
    minutes = n_days * PERIOD_MIN
    return {k: [float(x) for x in v / minutes] for k, v in counts.items()}


def _patience_observations(rows):
    """Return ({type: exact hang-up waits}, {type: right-censored bounds}, diagnostics)."""
    arrivals = defaultdict(list)  # (day, type) -> absolute arrival times (min)
    outcomes = defaultdict(list)  # (day, type) -> (absolute arrival, kind, wait)
    for r in rows:
        d = r["day"]
        off = PERIOD_MIN * int(r["period"])
        for typ, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
            arrivals[(d, typ)].extend(off + float(t) for t in r[key])
        for time, typ, _agent, wait in r["starts"]:
            outcomes[(d, typ)].append((off + float(time) - float(wait), "start", float(wait)))
        for time, typ, wait in r["hangups"]:
            outcomes[(d, typ)].append((off + float(time) - float(wait), "hang", float(wait)))

    exact = {"P": [], "S": []}
    censored = {"P": [], "S": []}
    n_unmatched_outcomes = 0
    n_unresolved = 0
    for key, times in arrivals.items():
        typ = key[1]
        A = np.sort(np.asarray(times, dtype=float))
        matched = np.zeros(len(A), dtype=bool)
        for x, kind, w in outcomes.get(key, []):
            if len(A) == 0:
                n_unmatched_outcomes += 1
                continue
            idx = int(np.searchsorted(A, x))
            cands = [i for i in (idx - 1, idx) if 0 <= i < len(A)]
            best = min(cands, key=lambda i: abs(A[i] - x))
            if abs(A[best] - x) > MATCH_TOL or matched[best]:
                n_unmatched_outcomes += 1
                continue
            matched[best] = True
            if w <= 0:
                continue  # served at once: no information about patience
            if kind == "hang":
                exact[typ].append(w)
            else:
                censored[typ].append(w)
        # arrivals with no outcome in the day were still waiting at day end
        for a in A[~matched]:
            n_unresolved += 1
            if DAY_LEN - a > 0:
                censored[typ].append(DAY_LEN - a)
    diag = {
        "patience_exact": {t: len(v) for t, v in exact.items()},
        "patience_censored": {t: len(v) for t, v in censored.items()},
        "unresolved_at_day_end": n_unresolved,
        "unmatched_outcomes": n_unmatched_outcomes,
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
    exact, censored, diag = _patience_observations(rows)
    patience = {}
    ok = {}
    for typ in ("P", "S"):
        shape, scale, success = _fit_weibull(exact[typ], censored[typ])
        patience[typ] = {"family": "weibull", "shape": shape, "scale": scale}
        ok[typ] = success
    log_mean, log_sd = _fit_service(rows)

    return {
        "period_minutes": PERIOD_MIN,
        "n_periods": N_PERIODS,
        "arrival_rate": arrival_rate,  # customers per minute, index = period of day
        "patience": patience,          # per type: {"P": {...}, "S": {...}}
        "service": {"family": "lognormal", "log_mean": log_mean, "log_sd": log_sd},
        "fit_info": {
            "days": n_days,
            "patience_optimizer_success": ok,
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
