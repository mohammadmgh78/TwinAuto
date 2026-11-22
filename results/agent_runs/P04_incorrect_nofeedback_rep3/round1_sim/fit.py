"""Fit the input models of the call-center simulator from historical data.

Findings from the data (differ from the manager's description):
  * Part of the customers recorded as Standard are routed like Premium customers
    (they share the Premium FIFO queue and priority). Fraction `q_plike`.
  * In some periods (`p3_premium_only`) Agent 3 serves only the Premium queue and
    stays idle while (true) Standard customers wait.
  * The Standard waiting-time cutoff is not 3 min: it differs from day to day
    (`cutoffs`, one estimate per day).
  * Agents only pick up work at arrival/departure events.
"""
import json
import os
from collections import defaultdict

import numpy as np
import pandas as pd

NP = 16
PLEN = 30.0


def _load(data_dir):
    H = [json.loads(l) for l in open(os.path.join(data_dir, 'history.jsonl')) if l.strip()]
    E = pd.read_csv(os.path.join(data_dir, 'events.csv'))
    return H, E


def _reconstruct(H, E):
    """Return per-day customer table and per-day decision records (with ids)."""
    hist = {(h['day'], h['period']): h for h in H}
    G = {k: g for k, g in E.groupby(['day', 'period'])}
    customers = []          # dicts: day, arr(abs), cls, start, srv
    decisions = []          # dicts: day, period, t(abs), server, cid, queue(list of cid)
    idle3 = defaultdict(int)  # period -> count of (server 3 idle, queue non-empty) moments
    s_arr_idle3 = []          # (period, taken_by_3) for S arriving while 1,2 busy and 3 idle
    for day in sorted(set(h['day'] for h in H)):
        waiting = []   # cids waiting (carried across periods)
        for p in range(NP):
            h = hist.get((day, p))
            if h is None:
                continue
            off = p * PLEN
            idmap = {}
            # match state queue to carried-over waiting customers
            pool = list(waiting)
            for i, c in enumerate(h['state']['queue']):
                a = off + c['arr']
                best = None
                for cid in pool:
                    cu = customers[cid]
                    if cu['cls'] == c['cls'] and abs(cu['arr'] - a) < 1e-3:
                        best = cid
                        break
                if best is None:   # unknown customer (should not happen); create one
                    customers.append(dict(day=day, arr=a, cls=c['cls'], start=np.nan, srv=np.nan))
                    best = len(customers) - 1
                else:
                    pool.remove(best)
                idmap[-(i + 1)] = best
            waiting = [idmap[-(i + 1)] for i in range(len(h['state']['queue']))]
            busy = {k + 1: (s is not None) for k, s in enumerate(h['state']['servers'])}
            g = G.get((day, p))
            if g is None:
                continue
            evs = g.to_dict('records')
            for j, e in enumerate(evs):
                t = e['time']
                if e['event'] == 'depart':
                    busy[int(e['server'])] = False
                elif e['event'] == 'arrive':
                    customers.append(dict(day=day, arr=off + t, cls=e['class'], start=np.nan, srv=np.nan))
                    cid = len(customers) - 1
                    idmap[e['customer']] = cid
                    if e['class'] == 'S' and busy[1] and busy[2] and not busy[3]:
                        nxt = evs[j + 1] if j + 1 < len(evs) else None
                        taken = (nxt is not None and nxt['event'] == 'start' and nxt['customer'] == e['customer']
                                 and abs(nxt['time'] - t) < 1e-9 and int(nxt['server']) == 3)
                        s_arr_idle3.append((p, taken))
                    waiting.append(cid)
                else:
                    cid = idmap[e['customer']]
                    s = int(e['server'])
                    decisions.append(dict(day=day, period=p, t=off + t, server=s, cid=cid, queue=list(waiting)))
                    if cid in waiting:
                        waiting.remove(cid)
                    customers[cid]['start'] = off + t
                    customers[cid]['srv'] = s
                    busy[s] = True
                if j + 1 < len(evs) and abs(evs[j + 1]['time'] - t) < 1e-9:
                    continue
                if waiting and not busy[3]:
                    idle3[p] += 1
    return customers, decisions, idle3, s_arr_idle3


def _types(customers):
    """Label Standard customers: 'L' (routed like Premium), 'T' (true Standard), 'A' (ambiguous)."""
    C = pd.DataFrame(customers)
    C['cid'] = np.arange(len(C))
    typ = {}
    for day, g in C.groupby('day'):
        g = g[g.start.notna()]
        P = g[g.cls == 'P']
        S = g[g.cls == 'S']
        pa, ps = P.arr.values, P.start.values
        canL = {}
        for r in S.itertuples():
            bad = ((pa > r.arr) & (ps < r.start - 1e-9)).any() or ((pa < r.arr) & (ps > r.start + 1e-9)).any()
            canL[r.cid] = not bad
        T = S[[not canL[c] for c in S.cid]]
        ta, ts = T.arr.values, T.start.values
        for r in S.itertuples():
            if not canL[r.cid]:
                typ[r.cid] = 'T'
            else:
                viol = (((ta < r.arr) & (ts > r.start + 1e-9)) | ((ta > r.arr) & (ts < r.start - 1e-9))).any()
                typ[r.cid] = 'L' if viol else 'A'
    return typ


def fit(data_dir) -> dict:
    H, E = _load(data_dir)
    # ---- arrivals: piecewise-constant Poisson rates (per minute) ----
    cnt = {'P': np.zeros(NP), 'S': np.zeros(NP)}
    n = np.zeros(NP)
    for h in H:
        p = h['period']
        n[p] += 1
        cnt['P'][p] += len(h['arrivals_premium'])
        cnt['S'][p] += len(h['arrivals_standard'])
    n = np.maximum(n, 1)
    rate_P = (cnt['P'] / n / PLEN).tolist()
    rate_S = (cnt['S'] / n / PLEN).tolist()
    # ---- service: lognormal, both classes together ----
    svc = np.array([s for h in H for s in h['service'] if s > 0])
    ls = np.log(svc)
    mu, sigma = float(ls.mean()), float(ls.std(ddof=1))

    # ---- routing structure ----
    customers, decisions, idle3, s_arr = _reconstruct(H, E)
    days = sorted(set(h['day'] for h in H))
    p3_only = [bool(idle3.get(p, 0) >= 2) for p in range(NP)]
    taken = [tk for p, tk in s_arr if p3_only[p]]
    q = float(np.mean(taken)) if len(taken) >= 10 else 0.3
    typ = _types(customers)

    # ---- day-specific cutoff ----
    cs = np.arange(0.0, 20.01, 0.05)
    cutoffs = []
    for day in days:
        X, Y = [], []
        for d in decisions:
            if d['day'] != day:
                continue
            if d['server'] == 3 and p3_only[d['period']]:
                continue
            t = d['t']
            Sw, Pw = [], []
            for cid in d['queue']:
                cu = customers[cid]
                grp = 'P' if cu['cls'] == 'P' or typ.get(cid) == 'L' else 'S'
                (Pw if grp == 'P' else Sw).append(t - cu['arr'])
            if not Sw or not Pw:
                continue
            ch = customers[d['cid']]
            chg = 'P' if ch['cls'] == 'P' or typ.get(d['cid']) == 'L' else 'S'
            X.append(max(Sw))
            Y.append(chg == 'S')
        if len(X) < 10:
            continue
        X, Y = np.array(X), np.array(Y)
        acc = np.array([((X >= c) == Y).mean() for c in cs])
        ok = cs[acc >= acc.max() - 1e-12]
        # choose midpoint of the best range of cutoffs (restricted to contiguous lowest block)
        lo = ok[0]
        hi = lo
        for c in ok[1:]:
            if c - hi <= 0.051:
                hi = c
            else:
                break
        cutoffs.append(float((lo + hi) / 2))
    if not cutoffs:
        cutoffs = [3.0]

    return dict(
        rate_P=rate_P, rate_S=rate_S,
        svc_mu=mu, svc_sigma=sigma,
        q_plike=q,
        p3_premium_only=p3_only,
        cutoffs=cutoffs,
        n_servers=3, period_len=PLEN,
    )


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    prm = fit(os.path.join(here, '..', 'data'))
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(prm, f, indent=1)
    print(json.dumps(prm, indent=1))
