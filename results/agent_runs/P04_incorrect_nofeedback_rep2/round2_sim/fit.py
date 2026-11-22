"""Fit the input models of the call-center simulator from a data folder.

Findings from the historical data (that differ from the manager's description):
  * Agent 3 does not serve some Standard customers who arrive in busy periods
    (it stays idle rather than take them).  This is a persistent per-customer
    property; its probability depends on the customer's arrival period.
  * The Premium/Standard choice follows the threshold rule, but the effective
    cutoff is ~5 min for agents 1-2 and much larger for agent 3, and the rule is
    applied noisily (sometimes the overall longest-waiting customer is taken,
    sometimes the other class).
  * Service times: one lognormal for both classes.
  * Arrivals: Poisson per class and period, with over-dispersion (gamma-mixed rate).
"""
import json
import os
from collections import defaultdict

import numpy as np
import pandas as pd

NPER = 16
PLEN = 30.0


def _load(data_dir):
    H = {}
    with open(os.path.join(data_dir, 'history.jsonl')) as f:
        for line in f:
            line = line.strip()
            if line:
                h = json.loads(line)
                H[(h['day'], h['period'])] = h
    ev = pd.read_csv(os.path.join(data_dir, 'events.csv'))
    return H, ev


def _replay(H, ev):
    """Replay the event log. Returns customer info and dispatch decisions."""
    info = {}
    decs = []
    for (d, p) in sorted(H):
        g = ev[(ev.day == d) & (ev.period == p)]
        st = H[(d, p)]['state']
        gid = {}
        waiting = []
        sv = [None] * 3
        for i, q in enumerate(st['queue']):
            k = (d, round(p * PLEN + q['arr'], 3))
            gid[-(i + 1)] = k
            info.setdefault(k, dict(cls=q['cls'], arr=p * PLEN + q['arr'], ref3=0, srv=None,
                                    per=int(np.floor((p * PLEN + q['arr']) / PLEN))))
            waiting.append(-(i + 1))
        for i, s in enumerate(st['servers']):
            if s:
                k = (d, round(p * PLEN + s['arr'], 3))
                gid[-(100 + i)] = k
                sv[i] = k
        g = g.sort_values('time', kind='stable')
        for t, gg in g.groupby('time', sort=True):
            evs = list(gg.itertuples(index=False))
            T = p * PLEN + t
            for e in evs:
                if e.event == 'arrive':
                    k = (d, round(T, 3))
                    gid[e.customer] = k
                    info[k] = dict(cls=e.cls, arr=T, ref3=0, srv=None, per=p)
                    waiting.append(e.customer)
                elif e.event == 'depart':
                    sv[int(e.server) - 1] = None
            free = [j + 1 for j in range(3) if sv[j] is None]
            starts = [e for e in evs if e.event == 'start']
            W = [gid[c] for c in waiting if c in gid]
            ch = [(int(e.server), gid.get(e.customer)) for e in starts]
            decs.append(dict(day=d, period=p, T=T, free=free, W=W, ch=ch))
            chosen = {c[1] for c in ch}
            for e in starts:
                k = gid.get(e.customer)
                sv[int(e.server) - 1] = k
                if e.customer in waiting:
                    waiting.remove(e.customer)
                if k in info:
                    info[k]['srv'] = int(e.server)
            if 3 in free and not any(c[0] == 3 for c in ch):
                for k in W:
                    if k not in chosen and k in info and info[k]['cls'] == 'S':
                        info[k]['ref3'] += 1
    return info, decs


def fit(data_dir) -> dict:
    H, ev = _load(data_dir)
    ev = ev.rename(columns={'class': 'cls'})
    days = sorted({k[0] for k in H})

    # ---------------- arrivals ----------------
    lam = {}
    disp = {}
    for cls, key in (('P', 'arrivals_premium'), ('S', 'arrivals_standard')):
        cnt = np.array([[len(H[(d, p)][key]) if (d, p) in H else np.nan for p in range(NPER)] for d in days], float)
        m = np.nanmean(cnt, axis=0)
        lam[cls] = [float(x) / PLEN for x in m]
        v = np.nanvar(cnt, axis=0, ddof=1) if len(days) > 1 else m
        # gamma-Poisson: var = m + m^2/k  ->  1/k = (var-m)/m^2 ; pooled estimate
        num = np.nansum(v - m)
        den = np.nansum(m ** 2)
        inv_k = max(num / den, 0.0) if den > 0 else 0.0
        disp[cls] = float(inv_k)

    # ---------------- service ----------------
    svc = np.concatenate([np.asarray(H[k]['service'], float) for k in H if H[k]['service']])
    svc = svc[svc > 0]
    ls = np.log(svc)
    mu, sigma = float(ls.mean()), float(ls.std(ddof=1))

    # ---------------- routing / dispatch ----------------
    info, decs = _replay(H, ev)

    # service time depends on the customer's own waiting time (step at w_step)
    W_, L_ = [], []
    for (d, p) in sorted(H):
        g = ev[(ev.day == d) & (ev.period == p) & (ev.event == 'start')].sort_values('time', kind='stable')
        sl = H[(d, p)]['service']
        arrmap = {}
        st = H[(d, p)]['state']
        for i, q in enumerate(st['queue']):
            arrmap[-(i + 1)] = q['arr']
        ga = ev[(ev.day == d) & (ev.period == p) & (ev.event == 'arrive')]
        for e in ga.itertuples(index=False):
            arrmap[e.customer] = e.time
        for e, s in zip(g.itertuples(index=False), sl):
            if e.customer in arrmap and s > 0:
                W_.append(e.time - arrmap[e.customer])
                L_.append(np.log(s))
    W_, L_ = np.array(W_), np.array(L_)
    svc_step, mu_lo, mu_hi = None, mu, mu
    if len(L_) > 50:
        bestll = -np.inf
        for ws in np.arange(1.0, 15.01, 0.25):
            lo, hi = L_[W_ < ws], L_[W_ >= ws]
            if len(lo) < 20 or len(hi) < 20:
                continue
            rss = np.sum((lo - lo.mean()) ** 2) + np.sum((hi - hi.mean()) ** 2)
            ll = -0.5 * len(L_) * np.log(rss / len(L_))
            if ll > bestll:
                bestll = ll
                svc_step, mu_lo, mu_hi = float(ws), float(lo.mean()), float(hi.mean())
                sigma = float(np.sqrt(rss / (len(L_) - 2)))
        # keep the step only if clearly better than a single lognormal (LR test)
        rss0 = np.sum((L_ - L_.mean()) ** 2)
        ll0 = -0.5 * len(L_) * np.log(rss0 / len(L_))
        if svc_step is None or 2 * (bestll - ll0) < 15:
            svc_step, mu_lo, mu_hi = None, mu, mu
            sigma = float(ls.std(ddof=1))
    # agent-3 ineligibility probability by arrival period
    ref = np.zeros(NPER)
    tested = np.zeros(NPER)
    for k, r in info.items():
        if r['cls'] != 'S':
            continue
        p = min(max(int(r['per']), 0), NPER - 1)
        if r['ref3'] > 0 and r['srv'] != 3:
            ref[p] += 1
            tested[p] += 1
        elif r['srv'] == 3:
            tested[p] += 1
    q_not3 = [float(ref[p] / tested[p]) if tested[p] > 0 and ref[p] >= 3 else 0.0 for p in range(NPER)]

    # class-choice decisions with both classes available
    rows = []
    for x in decs:
        W = list(x['W'])
        done = set()
        for srv, k in sorted(x['ch'], key=lambda c: c[0]):
            if k is None or k not in info:
                continue
            P = [w for w in W if w in info and info[w]['cls'] == 'P' and w not in done]
            S = [w for w in W if w in info and info[w]['cls'] == 'S' and w not in done
                 and not (srv == 3 and info[w]['ref3'] > 0 and info[w]['srv'] != 3)]
            if P and S:
                hs = min(S, key=lambda w: info[w]['arr'])
                hp = min(P, key=lambda w: info[w]['arr'])
                rows.append((srv, x['T'] - info[hs]['arr'], x['T'] - info[hp]['arr'], info[k]['cls'] == 'S'))
            done.add(k)
    R = np.array(rows, float) if rows else np.zeros((0, 4))
    grid = np.arange(0.0, 20.01, 0.25)
    best = None
    for alpha in np.arange(0.0, 0.61, 0.05):
        for eps in (0.01, 0.02, 0.03, 0.05, 0.08, 0.12):
            tot = 0.0
            cs = []
            for grp in (0,):
                m = np.ones(len(R), bool)
                ws, wp, y = R[m, 1], R[m, 2], R[m, 3] > 0.5
                f = ws > wp
                Ls = []
                for c in grid:
                    pr = (1 - alpha) * (ws >= c) + alpha * f
                    pr = eps + (1 - 2 * eps) * pr
                    Ls.append(np.sum(np.where(y, np.log(pr), np.log(1 - pr))))
                i = int(np.argmax(Ls))
                tot += Ls[i]
                cs.append(float(grid[i]))
            if best is None or tot > best[0]:
                best = (tot, float(alpha), float(eps), cs)
    _, alpha, eps, cs = best

    prm = dict(
        n_servers=3,
        period_len=PLEN,
        lam_P=lam['P'], lam_S=lam['S'],
        inv_k_P=disp['P'], inv_k_S=disp['S'],
        svc_mu=mu, svc_sigma=sigma,
        svc_step=svc_step, svc_mu_lo=mu_lo, svc_mu_hi=mu_hi,
        q_not3=q_not3,
        cutoff=[cs[0], cs[0], cs[0]],
        fifo_prob=alpha,
        flip_prob=eps,
    )
    return _calibrate(prm, H)


def _crps(samples, y):
    x = np.asarray(samples, float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return None
    return float(np.mean(np.abs(x - y)) - 0.5 * np.mean(np.abs(x[:, None] - x[None, :])))


def _score(prm, H, reps=10, seed=12345):
    """Mean CRPS of simulated y vs recorded y, with arrivals/services fixed to history."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import simulator
    rng = np.random.default_rng(seed)
    tot, n = 0.0, 0
    for k in sorted(H):
        h = H[k]
        fx = {'arrivals_premium': h['arrivals_premium'], 'arrivals_standard': h['arrivals_standard'],
              'service': h['service']}
        ys = np.array([simulator.simulate_period(h['state'], h['period'], fx, rng, prm)['y'] for _ in range(reps)])
        for i, key in enumerate(('y1', 'y2')):
            a = h.get(key)
            if a is None or (isinstance(a, float) and np.isnan(a)):
                continue
            c = _crps(ys[:, i], a)
            if c is not None:
                tot += c
                n += 1
    return tot / max(n, 1)


def _calibrate(prm, H):
    """Refine the noisy dispatch-policy parameters by simulation (decision-level
    likelihood over-states the noise because of unobserved customer attributes)."""
    best = (_score(prm, H), dict(prm))
    c0 = prm['cutoff'][0]
    cands = sorted(set([round(x, 2) for x in np.arange(max(c0 - 3, 0.5), c0 + 3.01, 0.75)] + [c0]))
    for c in cands:
        for a in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
            for e in (0.0, 0.03, 0.05, 0.08, 0.12):
                q = dict(prm, cutoff=[float(c)] * 3, fifo_prob=a, flip_prob=e)
                sc = _score(q, H)
                if sc < best[0]:
                    best = (sc, q)
    prm = best[1]
    for f in (0.5, 0.75, 1.25, 1.5):
        q = dict(prm, q_not3=[min(1.0, f * x) for x in prm['q_not3']])
        sc = _score(q, H)
        if sc < best[0]:
            best = (sc, q)
    out = dict(best[1])
    out['calib_crps'] = best[0]
    return out


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    prm = fit(os.path.join(here, '..', 'data'))
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(prm, f, indent=1)
    print(json.dumps(prm, indent=1))
