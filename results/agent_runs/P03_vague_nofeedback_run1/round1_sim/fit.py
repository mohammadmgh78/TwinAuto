"""Fit the input models of the call-center simulator.

Model structure (inferred from the event log):
  * Arrivals: per class, a Poisson process with a rate that is constant within
    each of the 16 half-hour periods (rate estimated per period and class).
  * Service: i.i.d. lognormal durations, same for both classes and all agents.
  * Routing: a free customer goes to the idle agent with the lowest index.
  * Queue discipline (non-preemptive): FIFO inside each class. When an agent
    becomes free and both classes are waiting, a Standard customer is taken iff
        wait_of_head_Standard + c * (#Standard waiting) > T
    otherwise the head Premium customer is taken. T varies from day to day
    (one value per day); we model it as Normal(mu_T, sd_T), estimated from
    interval-censored per-day observations.
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import optimize, stats

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load(data_dir):
    hist = []
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        for line in f:
            line = line.strip()
            if line:
                hist.append(json.loads(line))
    events = pd.read_csv(os.path.join(data_dir, "events.csv"))
    return hist, events


def _fit_arrivals(hist):
    days_per_period = np.zeros(N_PERIODS)
    cnt = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    for h in hist:
        p = int(h["period"])
        days_per_period[p] += 1
        cnt["P"][p] += len(h["arrivals_premium"] or [])
        cnt["S"][p] += len(h["arrivals_standard"] or [])
    rates = {}
    overall = {k: v.sum() / max(days_per_period.sum(), 1) / PERIOD_LEN for k, v in cnt.items()}
    for k in ("P", "S"):
        r = []
        for p in range(N_PERIODS):
            if days_per_period[p] > 0:
                r.append(float(cnt[k][p] / days_per_period[p] / PERIOD_LEN))
            else:
                r.append(float(overall[k]))
        rates[k] = r
    return {"rate_premium": rates["P"], "rate_standard": rates["S"]}


def _fit_service(hist):
    s = np.concatenate([np.asarray(h["service"] or [], float) for h in hist])
    s = s[s > 0]
    logs = np.log(s)
    return {"dist": "lognormal", "mu": float(logs.mean()), "sigma": float(logs.std(ddof=1))}


def _decisions(hist, events):
    """Replay the event log and return, for every service start made while both
    classes were waiting, (day, head-S wait, #S waiting, chose_S)."""
    out = []
    ev = events.copy()
    ev["kls"] = ev["class"]
    groups = {k: g for k, g in ev.groupby(["day", "period"], sort=False)}
    for h in hist:
        d, p = h["day"], h["period"]
        g = groups.get((d, p))
        if g is None:
            continue
        g = g.sort_values("time", kind="stable")
        q = {}
        for i, c in enumerate(h["state"]["queue"]):
            q[-1 - i] = (float(c["arr"]), c["cls"])
        for r in g.itertuples(index=False):
            cust = int(r.customer)
            if r.event == "arrive":
                q[cust] = (float(r.time), r.kls)
            elif r.event == "start":
                if cust not in q:
                    continue
                Sw = [r.time - a for a, c in q.values() if c == "S"]
                Pw = [r.time - a for a, c in q.values() if c == "P"]
                arr, cls = q.pop(cust)
                if Sw and Pw:
                    out.append((d, max(Sw), len(Sw), cls == "S"))
    return pd.DataFrame(out, columns=["day", "ms", "nS", "y"])


def _day_intervals(dec, c):
    """Per day: best threshold interval (lo, hi) for score = ms + c*nS, and #errors."""
    res = []
    tot = 0
    for d, g in dec.groupby("day"):
        sc = (g.ms + c * g.nS).values
        y = g.y.values
        cand = np.unique(np.r_[-np.inf, sc])
        errs = np.array([((sc > t) != y).sum() for t in cand])
        e = errs.min()
        tot += e
        best = cand[errs == e]
        lo = best.min()
        # upper end: smallest score above the last optimal threshold
        above = sc[sc > best.max()]
        hi = above.min() if len(above) else np.inf
        res.append((d, lo, hi, e))
    return tot, res


def _f(x):
    return float(x) if np.isfinite(x) else None


def _fit_priority(hist, events):
    dec = _decisions(hist, events)
    default = {"c": 0.5, "mu_T": 5.0, "sd_T": 1.2, "day_T": []}
    if len(dec) < 5:
        return default
    # choose c minimising the misclassifications (per-day thresholds),
    # ties broken by the largest minimal separation margin
    best = None
    for c in np.round(np.arange(0.0, 2.001, 0.01), 2):
        tot, res = _day_intervals(dec, c)
        widths = [hi - lo for _, lo, hi, _ in res if np.isfinite(lo) and np.isfinite(hi)]
        margin = min(widths) if widths else 0.0
        key = (tot, -margin)
        if best is None or key < best[0]:
            best = (key, c, res)
    _, c, res = best
    # interval-censored normal MLE for T
    lo = np.array([r[1] for r in res], float)
    hi = np.array([r[2] for r in res], float)

    def nll(th):
        mu, ls = th
        sd = np.exp(ls)
        pr = stats.norm.cdf(hi, mu, sd) - stats.norm.cdf(lo, mu, sd)
        return -np.sum(np.log(np.clip(pr, 1e-300, None)))

    mids = [(a + b) / 2 for a, b in zip(lo, hi) if np.isfinite(a) and np.isfinite(b)]
    mu0 = float(np.mean(mids)) if mids else 5.0
    sd0 = float(np.std(mids)) if len(mids) > 1 else 1.0
    r = optimize.minimize(nll, [mu0, np.log(max(sd0, 0.1))], method="Nelder-Mead")
    mu, sd = float(r.x[0]), float(np.exp(r.x[1]))
    day_T = [
        {"day": int(d), "lo": _f(a), "hi": _f(b), "errors": int(e)}
        for d, a, b, e in res
    ]
    return {"c": float(c), "mu_T": mu, "sd_T": sd, "day_T": day_T}


def fit(data_dir) -> dict:
    hist, events = _load(data_dir)
    params = {
        "n_servers": 3,
        "period_length": PERIOD_LEN,
        "arrivals": _fit_arrivals(hist),
        "service": _fit_service(hist),
        "priority": _fit_priority(hist, events),
    }
    return json.loads(json.dumps(params))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    p = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=1)
    print(json.dumps({k: v for k, v in p.items() if k != "priority"}, indent=1))
    print({k: v for k, v in p["priority"].items() if k != "day_T"})
