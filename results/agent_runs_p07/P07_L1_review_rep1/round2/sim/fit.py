"""Estimate the input models of the call-centre simulator (see CLAUDE.md).

Input models estimated:
  * Arrivals: per type and per period p (0..15), a homogeneous Poisson rate
    = number of arrivals of that type in period p across all observed days
      / total observed minutes of period p (30 min per observed period).
  * Service requirements: one lognormal distribution for all customers,
    maximum-likelihood fit of mu and sigma (mean and std of log service time,
    population std, i.e. the MLE).
  * Choice below 5 minutes (rule 3): p(w) = 1 / (1 + exp(-(a + b w))), fitted by
    maximum likelihood to the rule-3 decisions found in history.jsonl.
"""
import bisect
import json
import os

import numpy as np
from scipy.optimize import minimize

N_PERIODS = 16
PERIOD_MINUTES = 30.0
WAIT_LIMIT = 5.0   # rule 1/3 threshold, minutes
TOL = 1e-5         # tolerance for matching rounded 'today' times (6 decimals in the data)


def _load_records(hist_path):
    records = []
    with open(hist_path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def _latest_record_per_day(records):
    """For each day, the record of its last period. Its state.today covers the whole
    day up to the start of that period (times relative to that start, so < 0)."""
    best = {}
    for r in records:
        d = r['day']
        if d not in best or r['period'] > best[d]['period']:
            best[d] = r
    return list(best.values())


def _choice_decisions(records):
    """Rule-3 decisions in the data: list of (w, took_standard).

    For each day, the arrivals, starts (time, type, agent, wait) and completions
    (time, type, agent, service) before the cut-off come from that day's latest
    state.today. Each start is matched to its arrival (same type, arrival time =
    start time - wait). A decision is a completion at time Tc on agent a with a
    start on agent a at Tc. The queue just before that start is the customers that
    arrived before Tc and had not started before it (customers starting at Tc on
    agents below a have already left; those on agents above a are still waiting).
    The decision is used if a Premium customer is waiting and the oldest Standard
    customer has waited less than WAIT_LIMIT.
    """
    out = []
    stats = {'decisions': 0, 'unmatched_starts': 0}
    for rec in _latest_record_per_day(records):
        today = rec['state']['today']
        arrivals = [(float(t), c) for t, c in today['arrivals']]
        arr_times = [a[0] for a in arrivals]
        starts = [(float(t), c, int(ag), float(w)) for t, c, ag, w in today['starts']]
        completions = [(float(t), c, int(ag), float(s)) for t, c, ag, s in today['completions']]

        # Match each start to its arrival: same type, arrival time = start time - wait.
        st_time = [float('inf')] * len(arrivals)
        st_agent = [None] * len(arrivals)
        for (t, c, ag, w) in starts:
            target = t - w
            lo = bisect.bisect_left(arr_times, target - 1e-4)
            hit = None
            for k in range(lo, len(arrivals)):
                if arr_times[k] > target + 1e-4:
                    break
                if arrivals[k][1] == c and abs(arr_times[k] - target) <= TOL * 10:
                    hit = k
                    break
            if hit is None:
                stats['unmatched_starts'] += 1
                continue
            st_time[hit] = t
            st_agent[hit] = ag

        for (tc, _, a, _) in completions:
            # a start on the same agent at the same instant
            starter = None
            for (t, c, ag, w) in starts:
                if ag == a and abs(t - tc) <= TOL:
                    starter = (t, c, ag, w)
                    break
            if starter is None:
                continue
            # queue just before that start
            queue = []
            for k in range(len(arrivals)):
                arr, cls = arrivals[k]
                if not arr < tc - TOL:
                    continue  # arrivals at Tc are processed after completions
                if st_time[k] > tc + TOL or (abs(st_time[k] - tc) <= TOL and st_agent[k] >= a):
                    queue.append((arr, cls))
            if not any(cls == 'P' for _, cls in queue):
                continue
            s_waits = [tc - arr for arr, cls in queue if cls == 'S']
            if not s_waits:
                continue
            w = max(s_waits)  # wait of the oldest Standard (earliest arrival = largest wait)
            if w >= WAIT_LIMIT:
                continue
            stats['decisions'] += 1
            out.append((w, 1 if starter[1] == 'S' else 0))
    return out, stats


def _fit_logistic(w, y):
    """Maximum likelihood fit of p(w) = 1/(1+exp(-(a+b w)))."""
    w = np.asarray(w, float)
    y = np.asarray(y, float)

    def nll(th):
        z = th[0] + th[1] * w
        return -np.sum(y * (-np.logaddexp(0.0, -z)) + (1.0 - y) * (-np.logaddexp(0.0, z)))

    res = minimize(nll, x0=np.zeros(2), method='BFGS')
    return float(res.x[0]), float(res.x[1]), bool(res.success)


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Return a JSON-serializable dict of parameters.
    """
    hist_path = os.path.join(data_dir, 'history.jsonl')
    records = _load_records(hist_path)

    n_p = [0] * N_PERIODS
    n_s = [0] * N_PERIODS
    minutes = [0.0] * N_PERIODS
    services = []
    for rec in records:
        p = int(rec['period'])
        n_p[p] += len(rec.get('arrivals_premium') or [])
        n_s[p] += len(rec.get('arrivals_standard') or [])
        minutes[p] += PERIOD_MINUTES
        services.extend(float(x) for x in (rec.get('service') or []))

    rate_p = [n_p[p] / minutes[p] if minutes[p] > 0 else 0.0 for p in range(N_PERIODS)]
    rate_s = [n_s[p] / minutes[p] if minutes[p] > 0 else 0.0 for p in range(N_PERIODS)]

    if not services:
        raise ValueError('no service requirements found in ' + hist_path)
    logs = np.log(np.asarray(services, dtype=float))
    mu = float(np.mean(logs))
    sigma = float(np.sqrt(np.mean((logs - mu) ** 2)))  # MLE (ddof = 0)

    decisions, dstats = _choice_decisions(records)
    if not decisions:
        raise ValueError('no rule-3 decisions found in ' + hist_path)
    w_arr = [d[0] for d in decisions]
    y_arr = [d[1] for d in decisions]
    a, b, ok = _fit_logistic(w_arr, y_arr)

    return {
        'arrival_rate': {
            'premium': rate_p,
            'standard': rate_s,
            'units': 'customers per minute, per period 0..15',
        },
        'service': {
            'family': 'lognormal',
            'mu': mu,
            'sigma': sigma,
            'units': 'minutes; mu and sigma of log(service time)',
        },
        'choice': {
            'family': 'logistic',
            'a': a,
            'b': b,
            'form': 'p(w) = 1/(1+exp(-(a+b*w))), probability the agent takes the oldest Standard',
            'converged': ok,
        },
        'observed': {
            'periods': len(records),
            'customers_started': len(services),
            'minutes_per_period': minutes,
            'arrivals_premium': n_p,
            'arrivals_standard': n_s,
            'rule3_decisions': len(decisions),
            'rule3_standard_taken': int(sum(y_arr)),
            'unmatched_starts': dstats['unmatched_starts'],
        },
    }


if __name__ == '__main__':
    import sys

    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out_path)
