"""Estimate the input models of the call-centre simulator from a data folder.

Input models (CLAUDE.md, System description, Input models):
  1. Calls: independent Poisson processes per type, one rate per type and
     half-hour period of the day (MLE = count / exposure).
  2. Patience: one Weibull(shape, scale) per type (P and S separately).
     Estimated by censored maximum likelihood from history.jsonl: a hang-up
     with wait w gives patience = w exactly; a customer that started service
     after a wait w gives patience > w (right-censored).
  3. Service: one lognormal(mu, sigma) for all customers, agents and periods
     (MLE on the log of the recorded service requirements).
  4. Standard-choice probability p: one constant, the share of queue decisions
     (Premium and Standard waiting, S* waited >= 2 min) that took a Standard
     customer. See _fit_standard_choice.

Only history.jsonl is read. events.csv is not used.
"""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

N_PERIODS = 16
PERIOD_MIN = 30.0


def _load_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    with open(path, encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def _weibull_mle_censored(exact, censored):
    """MLE of Weibull (shape k, scale lam) from exact and right-censored values.

    Exact value w:      log f(w)  = log(k/lam) + (k-1) log(w/lam) - (w/lam)^k
    Right-censored w:   log S(w)  = -(w/lam)^k
    Parameters are optimised on the log scale.
    """
    exact = np.asarray(exact, dtype=float)
    cens = np.asarray(censored, dtype=float)

    def neg_loglik(theta):
        k = math.exp(theta[0])
        lam = math.exp(theta[1])
        val = 0.0
        if exact.size:
            z = exact / lam
            val -= float(np.sum(math.log(k) - math.log(lam)
                                + (k - 1.0) * np.log(z) - z ** k))
        if cens.size:
            val += float(np.sum((cens / lam) ** k))
        return val

    pool = exact if exact.size else cens
    x0 = [math.log(1.5), math.log(max(float(np.mean(pool)), 1e-3))]
    res = minimize(neg_loglik, x0, method='Nelder-Mead',
                   options={'xatol': 1e-9, 'fatol': 1e-11, 'maxiter': 20000,
                            'maxfev': 20000})
    return float(math.exp(res.x[0])), float(math.exp(res.x[1])), bool(res.success)


_MATCH_TOL = 1e-5  # history times are rounded to 1e-6
_STD_PRIORITY_WAIT = 2.0


def _fit_standard_choice(rows):
    """Estimate p (input model 4) from history.jsonl only.

    Within each period, the waiting queue is rebuilt from the period's state,
    arrivals, starts and hang-ups. Order within an instant t: decisions (starts
    with wait > 0, after completions), then hang-ups, then arrivals (which are
    not waiting at the decision instant), then wait-0 starts of those arrivals.
    A decision counts when a Premium and a Standard customer are waiting and
    the longest-waiting Standard customer S* has waited >= 2 minutes; it is a
    success when the customer taken is Standard.
    """
    n_dec = 0
    n_std = 0
    n_unmatched = 0
    for r in rows:
        waiting = [{'cls': q['cls'], 'arr': float(q['arr'])} for q in r['state']['queue']]
        # Wait-0 starts are arrivals that start at once: they never queue.
        # Matched by (type, time) to the arrival list (times are rounded in starts).
        at_once = [(float(st[0]), st[1]) for st in r['starts'] if float(st[3]) == 0.0]
        items = []
        for st in r['starts']:
            t, cls, w = float(st[0]), st[1], float(st[3])
            if w > 0.0:
                items.append((t, 0, 'dec', cls, t - w))
        for h in r['hangups']:
            t, cls, w = float(h[0]), h[1], float(h[2])
            items.append((t, 1, 'hang', cls, t - w))
        for X, lst in (('P', r['arrivals_premium']), ('S', r['arrivals_standard'])):
            for x in lst:
                x = float(x)
                k = next((j for j, (ta, cx) in enumerate(at_once)
                          if cx == X and abs(ta - x) < _MATCH_TOL), None)
                if k is None:
                    items.append((x, 2, 'arr', X, x))  # waits (or is served later)
                else:
                    del at_once[k]
        items.sort(key=lambda it: (it[0], it[1]))
        n_unmatched += len(at_once)

        def find(cls, arr):
            for i, q in enumerate(waiting):
                if q['cls'] == cls and abs(q['arr'] - arr) < _MATCH_TOL:
                    return i
            return None

        for t, _, kind, cls, arr in items:
            if kind == 'dec':
                s_list = [q for q in waiting if q['cls'] == 'S']
                p_any = any(q['cls'] == 'P' for q in waiting)
                if s_list and p_any:
                    s_star = min(s_list, key=lambda q: q['arr'])
                    if t - s_star['arr'] >= _STD_PRIORITY_WAIT - _MATCH_TOL:
                        n_dec += 1
                        if cls == 'S':
                            n_std += 1
                i = find(cls, arr)
                if i is None:
                    n_unmatched += 1
                else:
                    del waiting[i]
            elif kind == 'hang':
                i = find(cls, arr)
                if i is None:
                    n_unmatched += 1
                else:
                    del waiting[i]
            else:  # 'arr': a customer that joins the queue
                waiting.append({'cls': cls, 'arr': arr})

    p = n_std / n_dec if n_dec > 0 else 0.0
    return p, {'n_decisions': n_dec, 'n_standard_taken': n_std,
               'n_unmatched_records': n_unmatched}


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _load_history(data_dir)
    days = {int(r['day']) for r in rows}
    n_days = len(days)
    exposure = n_days * PERIOD_MIN  # minutes of observed time per period-of-day

    counts = {'P': np.zeros(N_PERIODS), 'S': np.zeros(N_PERIODS)}
    services = []
    # per type: patience known exactly (hang-ups) / patience > w (served after w)
    exact_w = {'P': [], 'S': []}
    cens_w = {'P': [], 'S': []}

    for r in rows:
        p = int(r['period'])
        counts['P'][p] += len(r['arrivals_premium'])
        counts['S'][p] += len(r['arrivals_standard'])
        services.extend(float(s) for s in r['service'])
        for h in r['hangups']:
            exact_w[h[1]].append(float(h[2]))
        for st in r['starts']:
            w = float(st[3])
            if w > 0.0:
                cens_w[st[1]].append(w)

    rate_P = counts['P'] / exposure
    rate_S = counts['S'] / exposure

    pat = {}
    pat_ok = {}
    for X in ('P', 'S'):
        shape, scale, ok = _weibull_mle_censored(exact_w[X], cens_w[X])
        pat[X] = {'shape': shape, 'scale': scale}
        pat_ok[X] = ok

    logs = np.log(np.asarray(services, dtype=float))
    mu = float(np.mean(logs))
    sigma = float(np.std(logs))  # MLE (ddof=0)

    p_std, choice_info = _fit_standard_choice(rows)

    return {
        'arrival_rate': {'P': [float(x) for x in rate_P],
                         'S': [float(x) for x in rate_S]},
        'patience': pat,  # {'P': {shape, scale}, 'S': {shape, scale}}
        'service': {'mu': mu, 'sigma': sigma},
        'standard_choice_prob': p_std,
        'info': {
            'standard_choice': choice_info,
            'n_days': n_days,
            'n_arrivals_P': int(counts['P'].sum()),
            'n_arrivals_S': int(counts['S'].sum()),
            'n_patience_exact': {X: len(exact_w[X]) for X in 'PS'},
            'n_patience_censored': {X: len(cens_w[X]) for X in 'PS'},
            'patience_optimizer_success': pat_ok,
            'n_services': len(services),
            'units': 'minutes',
        },
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out = os.path.join(here, 'params.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
