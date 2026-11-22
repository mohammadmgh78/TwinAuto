"""Estimate the input models of the call-center simulation from historical data.

Model structure (identified from data/):
  * Arrivals: per class, a Poisson process with a constant rate inside each of the
    16 half-hour periods (piecewise-constant non-homogeneous Poisson process).
  * Service: i.i.d. lognormal durations, same for both classes and all agents.
  * Server choice: an arriving/dispatched customer goes to the lowest-numbered idle agent.
  * Queue discipline: non-preemptive priority to Premium, FIFO within class, except that
    when the oldest waiting Standard customer has waited at least `std_threshold`
    minutes, that Standard customer is served first (aging rule).
"""
import json
import os

import numpy as np
import pandas as pd

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load(data_dir):
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        hist = [json.loads(l) for l in f if l.strip()]
    ev = pd.read_csv(os.path.join(data_dir, "events.csv"))
    return hist, ev


def _replay_decisions(hist, ev):
    """Reconstruct every 'start' decision: the queue contents at that moment, which
    customer was chosen, and which server was used among the idle ones."""
    decisions, server_choices = [], []
    groups = {k: g for k, g in ev.groupby(["day", "period"], sort=False)}
    for h in hist:
        e = groups.get((h["day"], h["period"]))
        if e is None:
            continue
        cust = {}
        for i, q in enumerate(h["state"]["queue"]):
            cust[-1 - i] = (q["arr"], q["cls"])
        n_p = len(h["arrivals_premium"])
        for i, a in enumerate(h["arrivals_premium"]):
            cust[i] = (a, "P")
        for i, a in enumerate(h["arrivals_standard"]):
            cust[n_p + i] = (a, "S")
        busy = {j + 1: (s is not None) for j, s in enumerate(h["state"]["servers"])}
        queue = [-1 - i for i in range(len(h["state"]["queue"]))]
        for r in e.itertuples(index=False):
            c, t = int(r.customer), float(r.time)
            if r.event == "arrive":
                queue.append(c)
            elif r.event == "depart":
                busy[int(r.server)] = False
            elif r.event == "start":
                if c not in cust or c not in queue:
                    continue
                idle = sorted(j for j in busy if not busy[j])
                server_choices.append((idle, int(r.server)))
                q = [(cust[x][1], t - cust[x][0]) for x in queue]
                decisions.append((cust[c][1], q))
                queue.remove(c)
                busy[int(r.server)] = True
    return decisions, server_choices


def _fit_threshold(decisions):
    """Aging threshold for Standard customers: choose T minimising misclassified
    decisions, where the rule predicts 'S' iff oldest Standard wait >= T."""
    pts = []  # (oldest S wait, chose S?)
    for chosen, q in decisions:
        classes = {c for c, _ in q}
        if classes == {"P", "S"}:
            pts.append((max(w for c, w in q if c == "S"), chosen == "S"))
    if not pts:
        return 5.0
    if not any(s for _, s in pts):
        return None  # strict priority: Standard never overtakes Premium
    pts.sort()
    w = np.array([p[0] for p in pts])
    s = np.array([p[1] for p in pts], dtype=int)
    # candidate thresholds: below all, between consecutive points, above all
    cands = np.concatenate([[w[0] - 1.0], (w[:-1] + w[1:]) / 2.0, [w[-1] + 1.0]])
    best, best_err = None, None
    for T in cands:
        err = np.sum((w >= T) != s.astype(bool))
        if best_err is None or err < best_err:
            best, best_err = [T], err
        elif err == best_err:
            best.append(T)
    T = float(np.median(best))
    # snap to a round value if very close (e.g. 5 minutes)
    lo_ok = w[(w < T) & (s == 0)]
    hi_ok = w[(w >= T) & (s == 1)]
    lo = lo_ok.max() if lo_ok.size else T
    hi = hi_ok.min() if hi_ok.size else T
    r = round(T * 2) / 2.0
    if lo < r <= hi:
        T = r
    return float(max(T, 0.0))


def fit(data_dir) -> dict:
    hist, ev = _load(data_dir)

    # ---- arrivals: piecewise-constant Poisson rates (per minute) ----
    counts = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    n_obs = np.zeros(N_PERIODS)
    for h in hist:
        p = int(h["period"])
        n_obs[p] += 1
        counts["P"][p] += len(h["arrivals_premium"])
        counts["S"][p] += len(h["arrivals_standard"])
    rates = {}
    for k in ("P", "S"):
        r = np.zeros(N_PERIODS)
        for p in range(N_PERIODS):
            if n_obs[p] > 0:
                r[p] = counts[k][p] / (n_obs[p] * PERIOD_LEN)
            else:
                tot = counts[k].sum() / max(n_obs.sum() * PERIOD_LEN, 1e-9)
                r[p] = tot
        rates[k] = r.tolist()

    # ---- service: lognormal MLE ----
    svc = np.array([x for h in hist for x in h["service"]], dtype=float)
    svc = svc[svc > 0]
    logs = np.log(svc)
    mu, sigma = float(logs.mean()), float(logs.std(ddof=0))

    # ---- dispatching rules ----
    decisions, server_choices = _replay_decisions(hist, ev)
    threshold = _fit_threshold(decisions)
    n_low = sum(1 for idle, s in server_choices if idle and s == idle[0])

    return {
        "n_servers": 3,
        "period_len": PERIOD_LEN,
        "arrival_rate_premium": rates["P"],
        "arrival_rate_standard": rates["S"],
        "service_dist": "lognormal",
        "service_mu": mu,
        "service_sigma": sigma,
        "std_threshold": threshold,
        "server_rule": "lowest_index",
        "server_rule_agreement": n_low / max(len(server_choices), 1),
        "n_service_obs": int(svc.size),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
