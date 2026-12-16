"""Estimate the input models of the call-centre simulator from history.jsonl.

Input models (as named in the System description):
  * Premium and Standard arrivals: Poisson, one rate per period (16 rates each),
    the same on every day. Estimated as arrivals / (number of days * 30 min).
  * Patience: one Weibull distribution for Premium customers and a separate one
    for Standard customers, the same in every period and on every day. Fitted by
    maximum likelihood, per type, with right-censoring:
      - a customer who hung up has an exact patience (equal to its wait);
      - a customer who started service after wait w is right-censored at w;
      - a customer still waiting at the end of the day (minute 480 of the day)
        is right-censored at its wait at that time.
    Censoring follows from history.jsonl only: each start or hang-up gives the
    customer's arrival time as (time - wait); arrivals with no matching exit
    within the same day are the customers still waiting at the day's end.
    Observations with wait 0 carry no information and are skipped.
  * Service times: one lognormal distribution for both types, all agents, every
    period and every day. Estimated by maximum likelihood from the recorded
    service requirements.

Only history.jsonl is read (events.csv is not needed for the parameters).
"""

import bisect
import json
import math
import os
import sys

import numpy as np
from scipy import optimize

PERIOD_MINUTES = 30.0
N_PERIODS = 16
DAY_END = N_PERIODS * PERIOD_MINUTES  # minute 480 of the day
MATCH_TOL = 1e-4  # history values are rounded to 1e-6 minutes


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _fit_weibull_censored(exact, censored):
    """MLE of Weibull(shape k, scale lam) with right-censored observations.

    log-lik = sum_exact [log k - log lam + (k-1) log(x/lam) - (x/lam)^k]
              - sum_censored (c/lam)^k
    """
    exact = np.asarray(exact, dtype=float)
    censored = np.asarray(censored, dtype=float)
    if exact.size == 0:
        raise ValueError("no exact patience observations (hang-ups with wait > 0)")

    def neg_loglik(theta):
        k = math.exp(theta[0])
        lam = math.exp(theta[1])
        z = exact / lam
        ll = np.sum(math.log(k) - math.log(lam) + (k - 1.0) * np.log(z) - z ** k)
        if censored.size:
            ll -= np.sum((censored / lam) ** k)
        return -ll

    all_obs = np.concatenate([exact, censored])
    theta0 = np.array([0.0, math.log(float(np.mean(all_obs)))])
    res = optimize.minimize(neg_loglik, theta0, method="Nelder-Mead",
                            options={"xatol": 1e-10, "fatol": 1e-10, "maxiter": 20000})
    res = optimize.minimize(neg_loglik, res.x, method="Nelder-Mead",
                            options={"xatol": 1e-10, "fatol": 1e-10, "maxiter": 20000})
    k = float(math.exp(res.x[0]))
    lam = float(math.exp(res.x[1]))
    return k, lam, bool(res.success)


def _patience_observations(rows):
    """Return {type: (exact_waits, censored_waits)} from history rows.

    Exits (starts and hang-ups) are matched to arrivals within each day by the
    implied arrival time (time - wait). Arrivals with no exit in their day are
    still waiting at the end of the day and are censored at DAY_END - arrival.
    """
    exact = {"P": [], "S": []}
    cens = {"P": [], "S": []}
    by_day = {}
    for r in rows:
        by_day.setdefault(r["day"], []).append(r)

    for day, drows in by_day.items():
        arrivals = {"P": [], "S": []}  # absolute day minutes
        exits = {"P": [], "S": []}     # (absolute arrival time, wait, is_hangup)
        for r in drows:
            base = int(r["period"]) * PERIOD_MINUTES
            for T, key in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
                arrivals[T].extend(base + float(x) for x in r.get(key, []))
            for s in r.get("starts", []):
                tm, T, _agent, w = s[0], s[1], s[2], float(s[3])
                exits[T].append((base + float(tm) - w, w, False))
            for h in r.get("hangups", []):
                tm, T, w = h[0], h[1], float(h[2])
                exits[T].append((base + float(tm) - w, w, True))

        for T in ("P", "S"):
            arr = sorted(arrivals[T])
            used = [False] * len(arr)
            for (arr_abs, w, is_hang) in exits[T]:
                # find an unused arrival within tolerance
                idx = bisect.bisect_left(arr, arr_abs - MATCH_TOL)
                matched = None
                while idx < len(arr) and arr[idx] <= arr_abs + MATCH_TOL:
                    if not used[idx]:
                        matched = idx
                        break
                    idx += 1
                if matched is not None:
                    used[matched] = True
                # exit observations
                if w > 0.0:
                    (exact if is_hang else cens)[T].append(w)
            # still waiting at the end of the day
            for i, a in enumerate(arr):
                if not used[i]:
                    w_end = DAY_END - a
                    if w_end > 0.0:
                        cens[T].append(w_end)
    return exact, cens


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)
    if not rows:
        raise ValueError("history.jsonl is empty")

    days = {r["day"] for r in rows}
    n_days = len(days)

    # --- Arrivals: one Poisson rate per period and type (per minute) ---
    counts = {"P": [0] * N_PERIODS, "S": [0] * N_PERIODS}
    for r in rows:
        p = int(r["period"])
        counts["P"][p] += len(r.get("arrivals_premium", []))
        counts["S"][p] += len(r.get("arrivals_standard", []))
    rate = {
        T: [counts[T][p] / (n_days * PERIOD_MINUTES) for p in range(N_PERIODS)]
        for T in ("P", "S")
    }

    # --- Patience: one censored Weibull per type ---
    exact, cens = _patience_observations(rows)
    patience = {}
    for T in ("P", "S"):
        shape, scale, ok = _fit_weibull_censored(exact[T], cens[T])
        patience[T] = {
            "family": "weibull",
            "shape": shape,
            "scale": scale,
            "n_exact": int(len(exact[T])),
            "n_censored": int(len(cens[T])),
            "optimizer_success": ok,
        }

    # --- Service: lognormal MLE ---
    svc = []
    for r in rows:
        svc.extend(float(x) for x in r.get("service", []))
    svc = np.asarray([x for x in svc if x > 0.0], dtype=float)
    if svc.size < 2:
        raise ValueError("not enough service observations")
    logs = np.log(svc)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs, ddof=0))

    return {
        "n_days": int(n_days),
        "arrival_rate": rate,  # per minute: rate["P"][period], rate["S"][period]
        "patience": patience,  # patience["P"], patience["S"]
        "service": {
            "family": "lognormal",
            "mu": mu,
            "sigma": sigma,
            "n": int(svc.size),
        },
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "params.json")
    params = fit(data_dir)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
