"""Estimate the input models of the call-center simulator from per-period history.

Estimated components
- arrivals: Poisson rate per period and class (mean count / 30 min).
- agent break: an agent that is idle at period boundaries on (almost) every
  day although customers are waiting is on break; it stops taking calls one
  period before the first such boundary and is back at the last one.
- service: lognormal; log-mean depends on the agent and on whether the customer
  waited at least `wait_thr` minutes; agent attribution and waits come from a
  replay of each period with the recorded arrivals and durations.
- dispatch cutoff (Standard promotion after 3 min).
- Standard-customer impatience with call-backs: calibrated by simulated method
  of moments (mean waits, number of starts, end-of-period queue length and lost
  customers per period of day) on a small grid.
"""
import itertools
import json
import os
import sys

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
T = 30.0
EPS = 1e-9


def _load(data_dir):
    rows = []
    with open(os.path.join(data_dir, 'history.jsonl')) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    rows.sort(key=lambda r: (r['day'], r['period']))
    return rows


def _arrivals(rows, nper):
    P = np.zeros(nper)
    S = np.zeros(nper)
    n = np.zeros(nper)
    for r in rows:
        p = r['period']
        P[p] += len(r['arrivals_premium'])
        S[p] += len(r['arrivals_standard'])
        n[p] += 1
    n[n == 0] = 1
    return {'P': (P / n / T).tolist(), 'S': (S / n / T).tolist()}


def _break(rows, nper):
    """Detect a scheduled agent break from boundary states."""
    best = None
    for i in range(3):
        idle_p = []
        for p in range(1, nper):
            R = [r for r in rows if r['period'] == p]
            busy_q = [r for r in R if r['state']['queue']]
            if len(R) == 0:
                continue
            frac_idle = np.mean([r['state']['servers'][i] is None for r in R])
            # idle while others are working and customers wait
            if len(busy_q) >= max(2, 0.3 * len(R)) and \
                    np.mean([r['state']['servers'][i] is None for r in busy_q]) >= 0.9 and frac_idle >= 0.9:
                idle_p.append(p)
        if idle_p:
            # contiguous block
            blk = [idle_p[0]]
            for p in idle_p[1:]:
                if p == blk[-1] + 1:
                    blk.append(p)
            if best is None or len(blk) > len(best[1]):
                best = (i, blk)
    if best is None:
        return None
    i, blk = best
    return {'agent': i, 'start': T * (blk[0] - 1), 'end': T * blk[-1]}


def _replay(r, cutoff, brk):
    """Deterministic replay (stated dispatch rule, no abandonment): returns
    [(agent, wait, duration), ...] for services started in the period."""
    st = r['state']
    queue = [(c['arr'], c['cls']) for c in st['queue']]
    free = [0.0 if s is None else s['total'] - s['elapsed'] for s in st['servers']]
    arr = sorted([(a, 'P') for a in r['arrivals_premium']] + [(a, 'S') for a in r['arrivals_standard']])
    svc = r['service']
    t0 = T * r['period']
    k = 0
    out = []
    t = 0.0
    ai = 0

    def unavail(i, t):
        return brk is not None and i == brk['agent'] and brk['start'] - EPS <= t0 + t < brk['end'] - EPS

    while True:
        while queue and k < len(svc):
            idle = [i for i in range(3) if free[i] <= t + EPS and not unavail(i, t)]
            if not idle:
                break
            S = [q for q in queue if q[1] == 'S']
            P = [q for q in queue if q[1] == 'P']
            if S and t - S[0][0] >= cutoff - EPS:
                c = S[0]
            elif P:
                c = P[0]
            else:
                c = S[0]
            queue.remove(c)
            out.append((idle[0], t - c[0], svc[k]))
            free[idle[0]] = t + svc[k]
            k += 1
        cand = []
        if ai < len(arr):
            cand.append(arr[ai][0])
        if queue:
            fut = [f for f in free if f > t + EPS]
            if brk is not None:
                be = brk['end'] - t0
                if t + EPS < be:
                    fut.append(be)
            if fut:
                cand.append(min(fut))
        if not cand or k >= len(svc):
            break
        tn = min(cand)
        if tn >= T:
            break
        t = tn
        while ai < len(arr) and arr[ai][0] <= t + EPS:
            queue.append(arr[ai])
            ai += 1
    return out


def _service(rows, cutoff, brk, wait_thr):
    X = []
    Y = []
    for r in rows:
        for ag, w, d in _replay(r, cutoff, brk):
            if d <= 0:
                continue
            X.append([ag == 0, ag == 1, ag == 2, w >= wait_thr - EPS])
            Y.append(np.log(d))
    X = np.array(X, float)
    Y = np.array(Y)
    # drop agents never observed
    cols = [j for j in range(3) if X[:, j].sum() > 0] + [3]
    b, *_ = np.linalg.lstsq(X[:, cols], Y, rcond=None)
    coef = dict(zip(cols, b))
    allmu = np.mean([coef[j] for j in range(3) if j in coef])
    mu = [float(coef.get(j, allmu)) for j in range(3)]
    res = Y - X[:, cols] @ b
    sigma = float(np.sqrt(np.sum(res ** 2) / max(len(Y) - len(cols), 1)))
    return {'mu': mu, 'd_wait': float(coef[3]), 'wait_thr': float(wait_thr), 'sigma': sigma}


def _smm_abandon(rows, base, grid=None, seed=12345, reps=6, w_rec=10.0):
    sys.path.insert(0, _HERE)
    import simulator as S
    pairs = [(rows[i], rows[i + 1]) for i in range(len(rows) - 1)
             if rows[i + 1]['day'] == rows[i]['day'] and rows[i + 1]['period'] == rows[i]['period'] + 1]
    nper = max(r['period'] for r in rows) + 1
    if not pairs:
        return {'rate_S': 0.5, 'p_retry': 0.75, 'retry_mean': 11.0}
    dat = {}
    for r, n in pairs:
        K = (len(r['state']['queue']) + len(r['arrivals_premium']) + len(r['arrivals_standard'])
             - len(r['service']) - len(n['state']['queue']))
        dat.setdefault(r['period'], []).append([r['y1'], r['y2'], len(r['service']), len(n['state']['queue']), K])

    def mean_rows(v):
        A = np.array(v, float)
        return np.array([np.nanmean(A[:, j]) if np.any(~np.isnan(A[:, j])) else 0.0 for j in range(A.shape[1])])

    target = {p: mean_rows(v) for p, v in dat.items()}
    scale = np.array([3.0, 3.0, 2.0, 2.0, 1.5])
    if grid is None:
        grid = list(itertools.product([0.3, 0.5, 0.8], [0.6, 0.75, 0.88], [6.0, 11.0, 18.0]))
    best = None
    for th, pr, rm in grid:
        par = json.loads(json.dumps(base))
        par['abandon'] = {'rate_S': th, 'p_retry': pr, 'retry_mean': rm}
        rng = np.random.default_rng(seed)
        sim = {}
        rec_err = 0.0
        n_rec = 0
        for r, n in pairs:
            fx = {'arrivals_premium': r['arrivals_premium'], 'arrivals_standard': r['arrivals_standard'],
                  'service': r['service']}
            ys = []
            for _ in range(reps):
                o = S._run(r['state'], r['period'], fx, rng, par)
                ys.append(o['y'])
                sim.setdefault(r['period'], []).append([o['y'][0], o['y'][1], o['nstart'], o['qlen'], o['lost']])
            ys = np.array(ys, float)
            # per-record error of the simulated mean outputs (prediction accuracy)
            for j, key in ((0, 'y1'), (1, 'y2')):
                obs = r[key]
                v = ys[:, j][~np.isnan(ys[:, j])]
                if obs is None or np.isnan(obs) or len(v) == 0:
                    continue
                rec_err += (obs - v.mean()) ** 2
                n_rec += 1
        loss = 0.0
        for p in target:
            loss += float(np.sum(((mean_rows(sim[p]) - target[p]) / scale) ** 2))
        loss += w_rec * np.sqrt(rec_err / max(n_rec, 1))
        if best is None or loss < best[0]:
            best = (loss, th, pr, rm)
    return {'rate_S': best[1], 'p_retry': best[2], 'retry_mean': best[3], 'smm_loss': best[0]}


def fit(data_dir, calibrate_abandon=True) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _load(data_dir)
    nper = max(16, max(r['period'] for r in rows) + 1)
    cutoff = 3.0
    brk = _break(rows, nper)
    params = {
        'dispatch': {'cutoff': cutoff},
        'break': brk,
        'arrivals': _arrivals(rows, nper),
        'service': _service(rows, cutoff, brk, wait_thr=3.0),
        'abandon': {'rate_S': 0.5, 'p_retry': 0.75, 'retry_mean': 11.0},
    }
    if calibrate_abandon:
        params['abandon'] = _smm_abandon(rows, params)
    return params


if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, '..', 'data')
    p = fit(d)
    with open(os.path.join(_HERE, 'params.json'), 'w') as f:
        json.dump(p, f, indent=2)
    print(json.dumps(p, indent=2))
