"""Estimate the input models of the call-center simulation from historical data.

Findings from the data (days 1-15):
* Arrivals: Poisson per class with a rate that is constant within each of the
  16 half-hour periods (count variance ~ mean, times uniform within a period).
* Service: lognormal, same for both classes (mu ~ 0.98, sigma ~ 0.475 on the log
  scale; mean ~ 3 min).
* Dispatch rule: the structure described by the manager is right, but the
  Standard-customer waiting cutoff is NOT always 3 minutes. Every dispatch
  decision recorded in events.csv is consistent with a single cutoff per day,
  and that cutoff differs between days (roughly 3 to 6.5 minutes). With the
  per-day cutoff the recorded y1/y2 are reproduced exactly. We therefore model
  the cutoff as a random per-day value ~ Uniform(a, b), fitted by
  interval-censored maximum likelihood from the per-day bounds.
"""
import json
import os

import numpy as np
import pandas as pd

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load_history(data_dir):
    with open(os.path.join(data_dir, 'history.jsonl')) as f:
        return [json.loads(line) for line in f if line.strip()]


def _cutoff_bounds(hist, events):
    """Per-day interval (lb, ub] containing the Standard cutoff, derived from
    every start event at which both a Standard and a Premium customer waited."""
    H = {(r['day'], r['period']): r for r in hist}
    bounds = {}
    for (d, p), g in events.groupby(['day', 'period'], sort=True):
        lb, ub = bounds.get(int(d), (0.0, np.inf))
        st = H[(d, p)]['state'] if (d, p) in H else {'queue': []}
        waiting = {-1 - j: (c['arr'], c['cls']) for j, c in enumerate(st['queue'])}
        for r in g.itertuples(index=False):
            if r.event == 'arrive':
                waiting[r.customer] = (r.time, r._6)
            elif r.event == 'start':
                if r.customer not in waiting:
                    continue
                S = [a for a, c in waiting.values() if c == 'S']
                has_p = any(c == 'P' for _, c in waiting.values())
                arr, cls = waiting.pop(r.customer)
                if S and has_p:
                    age = r.time - min(S)
                    if cls == 'S':
                        ub = min(ub, age)      # cutoff <= age
                    else:
                        lb = max(lb, age)      # cutoff > age
        bounds[int(d)] = (lb, ub)
    return bounds


def _fit_uniform_censored(bounds):
    lbs = np.array([b[0] for b in bounds.values()])
    ubs = np.array([b[1] for b in bounds.values()])
    if len(lbs) == 0:
        return 3.0, 3.0
    finite_ub = ubs[np.isfinite(ubs)]
    hi_cap = max(lbs.max(), finite_ub.max() if len(finite_ub) else lbs.max()) + 5.0
    ubs_c = np.where(np.isfinite(ubs), ubs, hi_cap)
    mids = np.where(np.isfinite(ubs), 0.5 * (lbs + ubs_c), lbs)
    lo0, hi0 = mids.min(), max(mids.max(), lbs.max())
    span = max(hi0 - lo0, 0.5)
    a_grid = np.linspace(max(0.0, lo0 - span), lo0 + 0.2 * span, 200)
    b_grid = np.linspace(hi0 - 0.2 * span, hi0 + span, 200)
    best, best_ab = -np.inf, (lo0, hi0)
    for a in a_grid:
        for b in b_grid:
            if b <= a + 1e-6:
                continue
            ov = np.minimum(ubs, b) - np.maximum(lbs, a)
            if np.any(ov <= 0):
                continue
            ll = np.sum(np.log(ov)) - len(ov) * np.log(b - a)
            if ll > best:
                best, best_ab = ll, (a, b)
    a, b = best_ab
    # small-sample correction: the MLE range of a uniform is biased narrow
    n = len(lbs)
    widen = (b - a) / max(n - 1, 1) / 2.0
    return float(max(0.0, a - widen)), float(b + widen)


def fit(data_dir) -> dict:
    hist = _load_history(data_dir)

    # arrival rates (per minute) per period and class
    cnt = {'P': np.zeros(N_PERIODS), 'S': np.zeros(N_PERIODS)}
    n = np.zeros(N_PERIODS)
    for r in hist:
        p = int(r['period'])
        n[p] += 1
        cnt['P'][p] += len(r['arrivals_premium'])
        cnt['S'][p] += len(r['arrivals_standard'])
    n = np.maximum(n, 1)
    rate_p = (cnt['P'] / n / PERIOD_LEN).tolist()
    rate_s = (cnt['S'] / n / PERIOD_LEN).tolist()

    # service: lognormal MLE on all recorded durations
    svc = np.array([s for r in hist for s in r['service'] if s > 0])
    logs = np.log(svc)
    mu, sigma = float(logs.mean()), float(logs.std(ddof=1))

    # standard-customer cutoff (per-day random)
    cutoff = {'dist': 'uniform', 'a': 3.0, 'b': 3.0, 'per_day_bounds': {}}
    ev_path = os.path.join(data_dir, 'events.csv')
    if os.path.exists(ev_path):
        ev = pd.read_csv(ev_path)
        bounds = _cutoff_bounds(hist, ev)
        a, b = _fit_uniform_censored(bounds)
        cutoff = {'dist': 'uniform', 'a': a, 'b': b,
                  'per_day_bounds': {str(d): [lb, (ub if np.isfinite(ub) else None)]
                                     for d, (lb, ub) in bounds.items()}}

    return {
        'n_servers': 3,
        'period_length': PERIOD_LEN,
        'arrival_rate_premium': rate_p,
        'arrival_rate_standard': rate_s,
        'service': {'dist': 'lognormal', 'mu': mu, 'sigma': sigma,
                    'mean': float(np.exp(mu + sigma ** 2 / 2))},
        'cutoff': cutoff,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, '..', 'data'))
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(params, f, indent=2)
    print(json.dumps({k: v for k, v in params.items()}, indent=2))
