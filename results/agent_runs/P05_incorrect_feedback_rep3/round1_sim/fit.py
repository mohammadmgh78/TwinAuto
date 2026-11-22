"""Estimate the input models of the call-center simulator from history.jsonl.

Structural findings (from data/history.jsonl, see notes in the report):
- Agent 2 takes a break: it finishes the call in progress at the start of period 5,
  starts no new call in periods 5 and 6, and comes back shortly after the start of
  period 7 (exponential delay, mean estimated here).
- Service times are lognormal; the log-mean is higher for Agent 3 and for customers
  who waited at least 3 minutes. Estimated by maximum likelihood on the calls in
  progress at the period starts (left-truncated at the elapsed time).
- Only Standard customers hang up; their patience is a mixture: a fraction with an
  exponential patience, the others never hang up. Estimated by matching the number
  of abandonments and of Standard customers in queue in replays of the history.
- Dispatch: each arriving Standard customer is reserved for one of the 'slot' agents
  (Agents 1 and 2; Agents 1 and 3 while Agent 2 is on break) whose reservation is
  empty, chosen at random. When an agent becomes free it takes its reserved customer
  if that customer has waited at least 3.5 minutes (best fit; 3 in the description); otherwise it serves the
  longest-waiting customer not reserved by another agent.
"""
import json
import math
import os

import numpy as np
from scipy import optimize, stats

N_PERIODS = 16
T = 30.0


def _load(data_dir):
    recs = []
    with open(os.path.join(data_dir, 'history.jsonl')) as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    return recs


def _arrival_rates(recs):
    rates = {'P': [], 'S': []}
    for p in range(N_PERIODS):
        rs = [r for r in recs if r['period'] == p]
        for cls, key in (('P', 'arrivals_premium'), ('S', 'arrivals_standard')):
            if rs:
                rates[cls].append(float(np.mean([len(r[key]) for r in rs]) / T))
            else:
                rates[cls].append(0.0)
    return rates


def _service_mle(recs, thr=3.0):
    rows = []
    for r in recs:
        for j, s in enumerate(r['state']['servers']):
            if s and s.get('total') is not None:
                wait = -s['arr'] - s['elapsed']
                rows.append((j, wait, s['total'], s['elapsed']))
    a = np.array(rows, dtype=float)
    lt = np.log(a[:, 2])
    le = np.log(np.maximum(a[:, 3], 1e-12))

    def nll(th):
        mu = th[0] + th[1] * (a[:, 0] == 1) + th[2] * (a[:, 0] == 2) + th[3] * (a[:, 1] >= thr)
        sd = math.exp(th[4])
        ll = stats.norm.logpdf(lt, mu, sd) - lt - stats.norm.logsf(le, mu, sd)
        return -ll.sum()

    res = optimize.minimize(nll, [1.0, 0.0, 0.4, 0.3, math.log(0.5)], method='Nelder-Mead',
                            options={'maxiter': 6000, 'xatol': 1e-6, 'fatol': 1e-8})
    th = res.x
    return {'svc_mu': [float(th[0]), float(th[0] + th[1]), float(th[0] + th[2])],
            'svc_wait_eff': float(th[3]), 'svc_sigma': float(math.exp(th[4])), 'svc_wait_thr': thr}


def _return_delay(recs, period=7, agent=1):
    """Delay after the period start before the returning agent starts its first call.

    Uses periods whose queue never empties: then all start times follow from the
    service durations alone and the delay is identified by the recorded end state."""
    idx = {(r['day'], r['period']): r for r in recs}
    delays = []
    for r in recs:
        if r['period'] != period or r['state']['servers'][agent] is not None:
            continue
        n = idx.get((r['day'], period + 1))
        if n is None or len(r['state']['queue']) < 8:
            continue
        exp = sorted((T - s['elapsed'], s['total']) for s in n['state']['servers'] if s and s['elapsed'] < T)
        best = None
        for on in np.arange(0.0, 6.0, 0.002):
            free = [0.0 if s is None else s['total'] - s['elapsed'] for s in r['state']['servers']]
            free[agent] = on
            svc = r['service']
            k = 0
            out = []
            while k < len(svc):
                t = min(free)
                j = free.index(t)
                if t >= T:
                    break
                out.append((t, svc[k]))
                free[j] = t + svc[k]
                k += 1
            if k != len(svc):
                continue
            got = sorted((t, s) for t, s in out if t + s > T)
            if len(got) != len(exp) or any(abs(g[1] - e[1]) > 1e-6 for g, e in zip(got, exp)):
                continue
            err = max([abs(g[0] - e[0]) for g, e in zip(got, exp)] + [0.0])
            if best is None or err < best[0]:
                best = (err, on)
        if best is not None and best[0] < 0.01:
            delays.append(best[1])
    if not delays:
        return 1.0, 0
    return float(max(np.mean(delays), 0.05)), len(delays)


def _obs_abandon(recs):
    idx = {(r['day'], r['period']): r for r in recs}
    out = []
    for r in recs:
        n = idx.get((r['day'], r['period'] + 1))
        if n is None:
            continue
        ab = (len(r['state']['queue']) + len(r['arrivals_premium']) + len(r['arrivals_standard'])
              - len(n['state']['queue']) - len(r['service']))
        nS = sum(1 for q in n['state']['queue'] if q['cls'] == 'S')
        out.append((r, ab, nS))
    return out


def _fit_patience(recs, params, seed=12345):
    """Fit (pi, mean) of the impatient fraction of Standard customers by simulated moments."""
    from simulator import simulate_period
    data = _obs_abandon(recs)
    obs_ab = sum(a for _, a, _ in data)
    obs_S = sum(s for _, _, s in data)

    def moments(pi, m, reps=2):
        p = dict(params)
        p['patience'] = {'S': [[pi, m], [1 - pi, None]], 'P': [[1.0, None]]}
        rng = np.random.default_rng(seed)
        ab = 0.0
        nS = 0.0
        for _ in range(reps):
            for r, _, _ in data:
                fixed = {'arrivals_premium': r['arrivals_premium'], 'arrivals_standard': r['arrivals_standard'],
                         'service': r['service']}
                o = simulate_period(r['state'], r['period'], fixed, rng, p, return_details=True)
                ab += o['n_ab'] / reps
                nS += sum(1 for q in o['end_state']['queue'] if q['cls'] == 'S') / reps
        return ab, nS

    best = None
    for pi in (0.3, 0.4, 0.5):
        for m in (2.0, 3.0, 4.5):
            ab, nS = moments(pi, m)
            loss = ((ab - obs_ab) / max(obs_ab, 1)) ** 2 + ((nS - obs_S) / max(obs_S, 1)) ** 2
            if best is None or loss < best[0]:
                best = (loss, pi, m)
    # local refinement
    _, pi0, m0 = best
    for pi in (pi0 - 0.05, pi0 - 0.025, pi0, pi0 + 0.025, pi0 + 0.05):
        for m in (m0 * 0.8, m0 * 0.9, m0, m0 * 1.1, m0 * 1.25):
            if not (0.02 < pi < 0.98) or m <= 0.1:
                continue
            ab, nS = moments(pi, m)
            loss = ((ab - obs_ab) / max(obs_ab, 1)) ** 2 + ((nS - obs_S) / max(obs_S, 1)) ** 2
            if loss < best[0]:
                best = (loss, pi, m)
    return float(best[1]), float(best[2])


def fit(data_dir) -> dict:
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    recs = _load(data_dir)
    params = {
        'arr_rate': _arrival_rates(recs),
        'breaks': {'1': [5, 6]},
        'return_period': {'1': [7]},
        'rule': 'slot',
        'slot_mode': 'arrival',
        'cutoff': 3.5,
        'slot_agents': [0, 1],
        'slot_agents_by_period': {'5': [0, 2], '6': [0, 2]},
        'slot_assign': 'random',
        'slot_init_p': 0.0,
    }
    params.update(_service_mle(recs))
    params['return_delay_mean'], _ = _return_delay(recs)
    params['patience'] = {'S': [[0.42, 3.2], [0.58, None]], 'P': [[1.0, None]]}
    pi, m = _fit_patience(recs, params)
    params['patience'] = {'S': [[pi, m], [1 - pi, None]], 'P': [[1.0, None]]}
    return params


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(here, '..', 'data')
    p = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(p, f, indent=1)
    print(json.dumps(p, indent=1))
