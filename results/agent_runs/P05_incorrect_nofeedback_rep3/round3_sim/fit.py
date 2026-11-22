"""Estimate the input models of the call-center simulator from per-period history records.

Usage:  python sim/fit.py [data_dir]      (writes sim/params.json)
"""
import json
import math
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

T = 30.0


def _load_records(data_dir):
    recs = []
    with open(os.path.join(data_dir, 'history.jsonl')) as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
    recs.sort(key=lambda r: (r['day'], r['period']))
    return recs


def _pairs(recs):
    """(record, next record of the same day)."""
    out = []
    for i in range(len(recs) - 1):
        if recs[i + 1]['day'] == recs[i]['day'] and recs[i + 1]['period'] == recs[i]['period'] + 1:
            out.append((recs[i], recs[i + 1]))
    return out


def _nan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


# ---------------------------------------------------------------- arrivals
def fit_arrivals(recs, n_periods):
    days = sorted({r['day'] for r in recs})
    rate = {'P': [0.0] * n_periods, 'S': [0.0] * n_periods}
    cnt = [0] * n_periods
    for r in recs:
        p = r['period']
        cnt[p] += 1
        rate['P'][p] += len(r['arrivals_premium'])
        rate['S'][p] += len(r['arrivals_standard'])
    for c in rate:
        rate[c] = [rate[c][p] / (max(cnt[p], 1) * T) for p in range(n_periods)]
    return rate


# ---------------------------------------------------------------- services
def fit_service(recs, pairs, n_agents):
    """Lognormal service: log D = mu + agent_shift[k] + wait_shift*[wait >= threshold] + sigma*Z.

    Calls still running at the end of the period in which they started are the only ones
    whose agent and waiting time are known.  They are length-biased (inclusion probability
    proportional to the duration), which for a lognormal adds sigma^2 to the log-mean and
    leaves sigma unchanged, so we regress log durations on agent dummies and a wait step
    and correct the intercept."""
    rows = []
    for r, n in pairs:
        for k, s in enumerate(n['state']['servers']):
            if s is None or s.get('total') is None or s['elapsed'] >= T or s['total'] >= T:
                continue
            w = -s['elapsed'] - s['arr']
            rows.append((k, math.log(s['total']), w))
    allsvc = np.log(np.array([x for r in recs for x in r['service'] if x > 0]))
    if len(rows) < 30:
        return {'mu': float(allsvc.mean()), 'sigma': float(allsvc.std()),
                'agent_shift': [0.0] * n_agents, 'wait_shift': 0.0, 'wait_threshold': 1e9}
    A = np.array(rows, float)
    agents = [k for k in range(1, n_agents) if np.sum(A[:, 0] == k) >= 15]

    def design(th):
        cols = [np.ones(len(A))] + [(A[:, 0] == k).astype(float) for k in agents]
        if th is not None:
            cols.append((A[:, 2] >= th).astype(float))
        return np.column_stack(cols)

    best = None
    for th in [None] + list(np.arange(0.5, 10.01, 0.25)):
        X = design(th)
        b = np.linalg.lstsq(X, A[:, 1], rcond=None)[0]
        sse = float(np.sum((A[:, 1] - X @ b) ** 2))
        if best is None or sse < best[0] - 1e-9:
            best = (sse, th, b)
    sse, th, b = best
    sigma = math.sqrt(sse / max(len(A) - len(b), 1))
    shift = [0.0] * n_agents
    for j, k in enumerate(agents):
        shift[k] = float(b[1 + j])
    out = {'mu': float(b[0]) - sigma ** 2, 'sigma': sigma, 'agent_shift': shift,
           'wait_shift': float(b[-1]) if th is not None else 0.0,
           'wait_threshold': float(th) if th is not None else 1e9}
    return out


# ---------------------------------------------------------------- breaks / pauses
def fit_breaks(recs, n_agents, n_periods):
    """An agent that is idle at the start of period p while customers wait (on most days)
    did not take calls during period p-1."""
    idle = np.zeros((n_agents, n_periods))
    withq = np.zeros(n_periods)
    for r in recs:
        if not r['state']['queue']:
            continue
        withq[r['period']] += 1
        for k, s in enumerate(r['state']['servers']):
            if s is None:
                idle[k, r['period']] += 1
    breaks = []
    off_mask = np.zeros((n_agents, n_periods), bool)
    for k in range(n_agents):
        offp = [p - 1 for p in range(1, n_periods)
                if withq[p] >= 3 and idle[k, p] / withq[p] >= 0.5]
        if offp:
            breaks.append({'agent': k, 'periods_off': sorted(offp)})
            for p in offp:
                off_mask[k, p + 1] = True
    # occasional pauses: share of boundaries (with a queue) where an agent is idle anyway
    best = None
    for k in range(n_agents):
        n_idle = sum(idle[k, p] for p in range(n_periods) if not off_mask[k, p])
        n_tot = sum(withq[p] for p in range(n_periods) if not off_mask[k, p])
        frac = n_idle / n_tot if n_tot else 0.0
        if best is None or frac > best[1]:
            best = (k, frac)
    return breaks, best


# ---------------------------------------------------------------- cutoff (day level)
def fit_cutoffs(pairs):
    """Standard customers that start service while an older Premium customer waits jumped
    the queue (they were urgent).  The smallest such wait on a day estimates that day's
    cutoff."""
    per_day = {}
    for r, n in pairs:
        q = n['state']['queue']
        for s in n['state']['servers']:
            if s is None or s['cls'] != 'S' or s['elapsed'] >= T:
                continue
            ts = -s['elapsed']
            w = ts - s['arr']
            older_p = [c for c in q if c['cls'] == 'P' and c['arr'] < s['arr']]
            if older_p and w >= 0.5:
                per_day.setdefault(r['day'], []).append(w)
    vals = [min(v) for v in per_day.values()]
    jumps = [w for v in per_day.values() for w in v]
    return (sorted(vals) if vals else [3.0]), jumps


# ---------------------------------------------------------------- simulation-based parts
def _lost_obs(pairs):
    out = []
    for r, n in pairs:
        lost = (len(r['state']['queue']) + len(r['arrivals_premium']) + len(r['arrivals_standard'])
                - len(r['service']) - len(n['state']['queue']))
        out.append(lost)
    return np.array(out, float)


def _sim_pass(pairs_or_recs, params, rng, reps, want):
    import simulator as S
    res = []
    for item in pairs_or_recs:
        r = item[0] if isinstance(item, tuple) else item
        fixed = {k: r[k] for k in ('arrivals_premium', 'arrivals_standard', 'service')}
        ys, ls = [], []
        for _ in range(reps):
            y = S.simulate_period(r['state'], r['period'], fixed, rng, params)['y']
            ys.append(y)
            if want == 'lost':
                info = S.LAST_INFO
                ls.append(len(r['state']['queue']) + len(r['arrivals_premium'])
                          + len(r['arrivals_standard']) - info['n_start'] - info['queue_end'])
        res.append((r, np.array(ys, float), float(np.mean(ls)) if ls else None))
    return res


def fit_patience(pairs, params, rng, grid_frac, grid_mean, n_periods):
    lost = _lost_obs(pairs)
    per_obs = np.zeros(n_periods)
    for (r, _), l in zip(pairs, lost):
        per_obs[r['period']] += l
    best = None
    for fr in grid_frac:
        for m in grid_mean:
            p = dict(params)
            p['patience'] = {'P': None, 'S': {'frac': fr, 'mean': m}}
            res = _sim_pass(pairs, p, np.random.default_rng(rng), 10, 'lost')
            per_sim = np.zeros(n_periods)
            for r, _, l in res:
                per_sim[r['period']] += l
            err = float(np.sum((per_sim - per_obs) ** 2))
            if best is None or err < best[0]:
                best = (err, fr, m)
    return {'P': None, 'S': {'frac': best[1], 'mean': best[2]}}


def fit_flag(recs, params, rng, grid, reps=12):
    best = None
    for q in grid:
        p = dict(params)
        p['flag_p'] = q
        res = _sim_pass(recs, p, np.random.default_rng(rng), reps, 'y')
        err = 0.0
        for r, ys, _ in res:
            with np.errstate(all='ignore'):
                m = np.nanmean(ys, axis=0) if np.isfinite(ys).any() else np.array([np.nan, np.nan])
            for k, key in enumerate(('y1', 'y2')):
                o = r[key]
                if _nan(o) or np.isnan(m[k]):
                    continue
                err += (m[k] - o) ** 2
        if best is None or err < best[0]:
            best = (err, q)
    return best[1]


# ---------------------------------------------------------------- main entry
def fit(data_dir, fast=False) -> dict:
    """Estimate the input models from the files in data_dir. Return a JSON-serializable dict."""
    import warnings
    warnings.filterwarnings('ignore')
    recs = _load_records(data_dir)
    pairs = _pairs(recs)
    n_periods = max(16, max(r['period'] for r in recs) + 1)
    n_agents = max(len(r['state']['servers']) for r in recs)

    params = {
        'n_periods': n_periods,
        'arrival_rate': fit_arrivals(recs, n_periods),
        'service': fit_service(recs, pairs, n_agents),
    }
    breaks, (pause_agent, idle_frac) = fit_breaks(recs, n_agents, n_periods)
    params['breaks'] = breaks
    # pause intensity from the share of boundaries where the agent is idle although customers
    # wait: time fraction paused ~ p*m / (mean service + p*m)
    sv = params['service']
    msvc = math.exp(sv['mu'] + sv['agent_shift'][pause_agent] + sv['sigma'] ** 2 / 2)
    pause_mean = 2.0
    pm = idle_frac * msvc / max(1e-9, 1 - idle_frac)
    params['pause_agent'] = int(pause_agent)
    params['pause_mean'] = pause_mean
    params['pause_p'] = float(min(0.5, pm / pause_mean))
    day_min, jumps = fit_cutoffs(pairs)
    params['cutoff'] = {'values': day_min}
    params['flag_p'] = 0.35
    params['patience'] = {'P': None, 'S': {'frac': 0.3, 'mean': 1.0}}

    if fast:
        return params
    seed = 2024  # common random numbers across candidates
    for _ in range(2):  # alternate: abandonment <-> queue-jump fraction
        params['patience'] = fit_patience(pairs, params, seed, [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6],
                                          [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0], n_periods)
        params['flag_p'] = fit_flag(recs, params, seed,
                                    [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
        if len(jumps) >= 10:
            params['cutoff'] = {'values': fit_cutoff_shift(recs, params, day_min, jumps, seed)}
    return params


def fit_cutoff_shift(recs, params, day_min, jumps, seed):
    """The smallest jump wait of a day overstates that day's cutoff (an urgent caller still
    waits for the next free agent).  Shift all day values so that the median wait of simulated
    queue-jumping Standard callers matches the observed median."""
    import simulator as S
    target = float(np.median(jumps))
    best = None
    for d in np.arange(0.0, -2.51, -0.25):
        p = dict(params)
        p['cutoff'] = {'values': [max(0.0, v + d) for v in day_min]}
        rng = np.random.default_rng(seed)
        S.PICKS = []
        S.DEBUG = []
        try:
            for r in recs:
                fixed = {k: r[k] for k in ('arrivals_premium', 'arrivals_standard', 'service')}
                for _ in range(3):
                    S.simulate_period(r['state'], r['period'], fixed, rng, p)
        finally:
            S.DEBUG = None
        sim_j = [a[2] for a in S.PICKS if a[0] == 'S' and not a[1]]
        S.PICKS = []
        if not sim_j:
            continue
        err = abs(float(np.median(sim_j)) - target)
        if best is None or err < best[0]:
            best = (err, d)
    d = best[1] if best else 0.0
    return [float(max(0.0, v + d)) for v in day_min]


if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(_HERE), 'data')
    p = fit(d)
    with open(os.path.join(_HERE, 'params.json'), 'w') as f:
        json.dump(p, f, indent=1)
    print(json.dumps(p, indent=1))
