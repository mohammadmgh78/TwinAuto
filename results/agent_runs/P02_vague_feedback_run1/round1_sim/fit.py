"""Estimate the input models of the call-center simulator.

Model:
  * Arrivals: per class, a Poisson process with a rate that is constant within
    each of the 16 half-hour periods (MLE: mean count / 30 min).
  * Service: i.i.d. lognormal durations (same for both classes and all agents).
  * Logic: 3 agents, lowest-index idle agent takes the next call; non-preemptive;
    Premium first (FIFO within class) unless the oldest waiting Standard
    customer has waited >= threshold minutes, in which case that Standard
    customer goes first. The threshold is estimated from the event log.
"""
import json
import os

import numpy as np
import pandas as pd

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    with open(os.path.join(data_dir, "history.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def _estimate_threshold(data_dir, history):
    """Estimate the Standard-customer aging threshold from the event log.

    At every service start where both classes are waiting, record the wait of
    the oldest Standard customer and whether a Standard customer was chosen.
    The threshold lies between the largest such wait where Premium was chosen
    and the smallest where Standard was chosen.
    """
    path = os.path.join(data_dir, "events.csv")
    if not os.path.exists(path):
        return 5.0
    ev = pd.read_csv(path)
    ev = ev.sort_index(kind="stable")
    groups = {k: g for k, g in ev.groupby(["day", "period"], sort=False)}
    lo, hi = 0.0, np.inf  # max oS when P chosen, min oS when S chosen over P
    for r in history:
        key = (r["day"], r["period"])
        if key not in groups:
            continue
        queue = {}
        for i, c in enumerate(r["state"]["queue"]):
            queue[-(i + 1)] = (c["arr"], c["cls"])
        nP = len(r["arrivals_premium"])
        arrs = {i: (a, "P") for i, a in enumerate(r["arrivals_premium"])}
        arrs.update({nP + i: (a, "S") for i, a in enumerate(r["arrivals_standard"])})
        for t, e, cid in zip(groups[key].time.values, groups[key].event.values,
                             groups[key].customer.values):
            cid = int(cid)
            if e == "arrive":
                if cid in arrs:
                    queue[cid] = arrs[cid]
            elif e == "start":
                if cid not in queue:
                    continue
                cls = queue[cid][1]
                waitsS = [t - a for a, c in queue.values() if c == "S"]
                hasP = any(c == "P" for _, c in queue.values())
                if waitsS and hasP:
                    oS = max(waitsS)
                    if cls == "P":
                        lo = max(lo, oS)
                    else:
                        hi = min(hi, oS)
                del queue[cid]
    if not np.isfinite(hi):
        return float(max(lo, 5.0))
    if hi <= lo:
        return float(hi)
    return float(0.5 * (lo + hi))


def fit(data_dir) -> dict:
    history = _load_history(data_dir)
    rates = {}
    for cls, field in (("P", "arrivals_premium"), ("S", "arrivals_standard")):
        counts = np.zeros(N_PERIODS)
        n_obs = np.zeros(N_PERIODS)
        for r in history:
            counts[r["period"]] += len(r[field])
            n_obs[r["period"]] += 1
        rate = np.where(n_obs > 0, counts / np.maximum(n_obs, 1) / PERIOD_LEN, 0.0)
        # periods never observed: fall back to the overall mean rate
        if (n_obs == 0).any():
            rate[n_obs == 0] = counts.sum() / max(n_obs.sum(), 1) / PERIOD_LEN
        rates[cls] = rate.tolist()

    s = np.concatenate([np.asarray(r["service"], float) for r in history
                        if r["service"]])
    s = s[s > 0]
    logs = np.log(s)
    mu, sigma = float(logs.mean()), float(logs.std())

    return {
        "rate_P": rates["P"],
        "rate_S": rates["S"],
        "service_dist": "lognormal",
        "service_mu": mu,
        "service_sigma": sigma,
        "standard_threshold": _estimate_threshold(data_dir, history),
        "n_servers": 3,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=2)
    print(json.dumps(p, indent=2))
