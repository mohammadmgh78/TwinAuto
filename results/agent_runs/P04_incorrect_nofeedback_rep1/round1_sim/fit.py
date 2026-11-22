"""Estimate input models of the call-center simulator from history.jsonl + events.csv.

Findings from the data (days 1-15) that differ from the manager's description:
  * The Standard cutoff is NOT always 3 min: it is constant within a day but varies
    between days (roughly 3 to 7.5 min). We estimate one cutoff per day and keep
    the list; the simulator draws a cutoff from it.
  * A fraction `p_upgrade` of Standard customers are queued as if they were Premium
    (they join the Premium FIFO line, interleaved with Premium by arrival time, and
    are not subject to the cutoff rule). Their recorded class is still Standard.
  * During busy periods ("restricted" periods) Agent 3 only serves the Premium line
    (Premium + upgraded Standard); it stays idle rather than take a normal Standard.
Everything else matches the description (3 agents, lowest-numbered free agent first,
non-preemptive, FIFO within lines, lognormal service shared by both classes,
Poisson arrivals with a rate per half-hour period and class).
"""
import json
import os

import numpy as np
import pandas as pd

T = 30.0
NPER = 16


def _load(data_dir):
    H = [json.loads(l) for l in open(os.path.join(data_dir, 'history.jsonl'))]
    E = pd.read_csv(os.path.join(data_dir, 'events.csv'))
    return H, E


def _customers(H, E):
    """Per-day customer table with global times (minutes since day start)."""
    Hk = {(h['day'], h['period']): h for h in H}
    cust = {}
    for (d, p), ev in E.groupby(['day', 'period']):
        h = Hk.get((d, p))
        if h is None:
            continue
        base = T * p
        arr = {}
        for i, c in enumerate(h['state']['queue']):
            arr[-(i + 1)] = (c['arr'], c['cls'])
        for i, s in enumerate(h['state']['servers']):
            if s:
                arr[-(100 + i)] = (s['arr'], s['cls'])
        nP = len(h['arrivals_premium'])
        for i, a in enumerate(h['arrivals_premium']):
            arr[i] = (a, 'P')
        for i, a in enumerate(h['arrivals_standard']):
            arr[nP + i] = (a, 'S')
        for r in ev.itertuples(index=False):
            if r.customer not in arr:
                continue
            a, k = arr[r.customer]
            key = (d, round(base + a, 5), k)
            c = cust.setdefault(key, {'day': d, 'arrive': base + a, 'cls': k,
                                      'start': np.nan, 'server': 0, 'depart': np.nan})
            if r.event == 'start':
                c['start'] = base + r.time
                c['server'] = int(r.server)
            elif r.event == 'depart':
                c['depart'] = base + r.time
    C = pd.DataFrame(list(cust.values()))
    C['start'] = C['start'].fillna(1e9)
    C['depart'] = C['depart'].fillna(1e9)
    return C


def _restricted_periods(C):
    """Periods in which agent 3 refuses Standard arrivals although it is the only free agent."""
    acc = np.zeros(NPER)
    ref = np.zeros(NPER)
    for d, g in C.groupby('day'):
        A = g.arrive.values; S = g.start.values; D = g.depart.values
        K = g.server.values; cls = g.cls.values
        for i in range(len(g)):
            if cls[i] != 'S':
                continue
            t = A[i]
            busy = set(K[(S <= t + 1e-9) & (D > t + 1e-9) & (np.arange(len(g)) != i)])
            if busy != {1, 2}:
                continue
            p = min(int(t // T), NPER - 1)
            if S[i] - t < 1e-6 and K[i] == 3:
                acc[p] += 1
            elif S[i] - t > 1e-6:
                ref[p] += 1
    restricted = [int(p) for p in range(NPER) if ref[p] >= 2 and ref[p] >= 0.25 * (ref[p] + acc[p])]
    return restricted, acc, ref


def _infer_day(g, c, restricted, return_labels=False):
    """Greedy consistency check of the dispatch rule for one day and cutoff c.
    Returns (#unexplained decisions, #decisions, #customers labelled 'upgraded')."""
    A = g.arrive.values; S = g.start.values; K = g.server.values.astype(int); cls = g.cls.values
    order = np.argsort(A)
    starts = [i for i in np.argsort(S) if S[i] < 1e8]
    lab = {}
    bad = tot = 0

    def pred(W, k, peak, t):
        N = [j for j in W if cls[j] == 'S' and lab.get(j, 'N') == 'N']
        Pq = [j for j in W if cls[j] == 'P' or lab.get(j) == 'U']
        if k == 3 and peak:
            return Pq[0] if Pq else None
        if N and t - A[N[0]] >= c:
            return N[0]
        if Pq:
            return Pq[0]
        return N[0] if N else None

    As = A[order]; Ss = S[order]; Ks = K[order]
    for i in starts:
        t = S[i]; k = K[i]
        m = (As <= t + 1e-9) & (Ss >= t - 1e-9) & ~((np.abs(Ss - t) < 1e-9) & (order != i) & (Ks < k))
        W = list(order[m])
        if len(W) < 2:
            continue
        tot += 1
        peak = min(int(t // T), NPER - 1) in restricted
        ok = False
        for first_x in (True, False):
            added = []
            for _ in range(60):
                p = pred(W, k, peak, t)
                if p == i:
                    ok = True
                    break
                done = False
                for x in ([i, p] if first_x else [p, i]):
                    if x is not None and cls[x] == 'S' and x not in lab:
                        lab[x] = 'U'; added.append(x); done = True
                        break
                if not done:
                    break
            if ok:
                break
            for x in added:
                del lab[x]
        if not ok:
            bad += 1
    nU = sum(v == 'U' for v in lab.values())
    if return_labels:
        return bad, tot, nU, lab
    return bad, tot, nU


def fit(data_dir) -> dict:
    H, E = _load(data_dir)
    # ---- arrivals: Poisson, piecewise-constant rate per period and class
    rate = {'P': [], 'S': []}
    for p in range(NPER):
        hp = [h for h in H if h['period'] == p]
        for k, key in (('P', 'arrivals_premium'), ('S', 'arrivals_standard')):
            n = np.mean([len(h[key]) for h in hp]) if hp else 0.0
            rate[k].append(float(n / T))
    # ---- service: lognormal (same for both classes)
    s = np.array([x for h in H for x in h['service']], float)
    s = s[s > 0]
    ls = np.log(s)
    mu, sigma = float(ls.mean()), float(ls.std(ddof=1))

    # ---- dispatch structure
    C = _customers(H, E)
    restricted, acc, ref = _restricted_periods(C)
    # probability a Standard customer is queued as Premium: estimated from Standard arrivals
    # that find only agent 3 free during restricted periods (agent 3 takes them iff upgraded)
    a = sum(acc[p] for p in restricted); r = sum(ref[p] for p in restricted)
    p_up = float((a + 1) / (a + r + 2)) if (a + r) > 0 else 0.25

    # per-day cutoff: smallest number of unexplained decisions, then fewest 'upgraded' labels
    grid = np.round(np.arange(1.0, 10.01, 0.25), 2)
    cutoffs = {}
    for d, g in C.groupby('day'):
        res = [(c,) + _infer_day(g, c, restricted) for c in grid]
        best_bad = min(x[1] for x in res)
        cand = [x for x in res if x[1] == best_bad]
        best_nU = min(x[3] for x in cand)
        cs = [x[0] for x in cand if x[3] == best_nU]
        cutoffs[int(d)] = float(np.median(cs))

    # P(upgraded | Standard customer still waiting at a period start, wait relative to cutoff).
    # Labels from the consistency check identify only some upgraded customers, so the
    # bucket frequencies are rescaled so that the short-wait bucket matches p_upgrade.
    edges = [3.0, 10.0]
    cnt = np.zeros(3); nu = np.zeros(3)
    for d, g in C.groupby('day'):
        g = g.reset_index(drop=True)
        c = cutoffs[int(d)]
        lab = _infer_day(g, c, restricted, return_labels=True)[3]
        A = g.arrive.values; S = g.start.values; cls = g.cls.values
        for p in range(1, NPER):
            t = T * p
            for i in np.where((A < t) & (S > t) & (cls == 'S'))[0]:
                b = int(np.searchsorted(edges, (t - A[i]) - c))
                cnt[b] += 1; nu[b] += lab.get(i) == 'U'
    frac = (nu + 0.5) / (cnt + 1.0)
    scale = p_up / frac[0] if frac[0] > 0 else 1.0
    qprob = [float(min(max(p_up, f * scale), 0.99)) for f in frac]
    qprob[0] = p_up

    return {
        'T': T,
        'n_servers': 3,
        'arrival_rate': rate,               # per minute, per period, by class
        'service_lognormal': {'mu': mu, 'sigma': sigma},
        'restricted_periods': restricted,   # agent 3 serves only the Premium line here
        'p_upgrade': p_up,                  # P(Standard customer queued as Premium)
        'queue_upgrade_prob': {'edges': edges, 'probs': qprob},
        'cutoff_by_day': cutoffs,           # estimated Standard cutoff (minutes) per day
        'cutoffs': [cutoffs[d] for d in sorted(cutoffs)],
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    prm = fit(os.path.join(here, '..', 'data'))
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(prm, f, indent=1)
    print(json.dumps(prm, indent=1))
