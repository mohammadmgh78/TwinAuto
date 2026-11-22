"""Fit input models and routing-logic parameters from data_dir (history.jsonl + events.csv)."""
import json, os
import numpy as np
import pandas as pd

NPER = 16


def _load(data_dir):
    H = [json.loads(l) for l in open(os.path.join(data_dir, 'history.jsonl'))]
    ev = pd.read_csv(os.path.join(data_dir, 'events.csv'))
    return H, ev


def _decisions(H, ev):
    """Replay the event log; return list of decision records."""
    recs = []
    groups = {k: g for k, g in ev.groupby(['day', 'period'], sort=False)}
    for h in H:
        day, per = h['day'], h['period']
        g = groups.get((day, per))
        if g is None:
            continue
        queue = [{'id': -1 - k, 'cls': q['cls'], 'arr': q['arr']} for k, q in enumerate(h['state']['queue'])]
        busy = [s is not None for s in h['state']['servers']]
        for t, gt in g.groupby('time', sort=False):
            trig = []
            for r in gt.itertuples():
                if r.event == 'arrive':
                    queue.append({'id': r.customer, 'cls': r._7, 'arr': r.time}); trig.append('arr')
                elif r.event == 'depart':
                    busy[int(r.server) - 1] = False; trig.append('dep')
            for r in gt.itertuples():
                if r.event != 'start':
                    continue
                m = [q for q in queue if q['id'] == r.customer]
                if not m:
                    continue
                ch = m[0]
                S = [q for q in queue if q['cls'] == 'S']; P = [q for q in queue if q['cls'] == 'P']
                recs.append(dict(day=day, srv=int(r.server), trig=trig, free=[i + 1 for i in range(3) if not busy[i]],
                                 nS=len(S), nP=len(P), wS=(t - S[0]['arr']) if S else np.nan,
                                 cls=ch['cls'], taken=True))
                busy[int(r.server) - 1] = True
                queue.remove(ch)
            if queue and not all(busy):
                S = [q for q in queue if q['cls'] == 'S']; P = [q for q in queue if q['cls'] == 'P']
                recs.append(dict(day=day, srv=None, trig=trig, free=[i + 1 for i in range(3) if not busy[i]],
                                 nS=len(S), nP=len(P), wS=(t - S[0]['arr']) if S else np.nan, cls=None, taken=False))
    return pd.DataFrame(recs)


def fit(data_dir):
    H, ev = _load(data_dir)
    # ---- arrivals: Poisson counts per period, uniform within period
    lamP = np.zeros(NPER); lamS = np.zeros(NPER); n = np.zeros(NPER)
    for h in H:
        p = h['period']; lamP[p] += len(h['arrivals_premium']); lamS[p] += len(h['arrivals_standard']); n[p] += 1
    n = np.maximum(n, 1)
    lamP /= n; lamS /= n
    # ---- service: lognormal pooled
    s = np.concatenate([np.asarray(h['service'], float) for h in H if h['service']])
    ls = np.log(s[s > 0])
    mu, sig = float(ls.mean()), float(ls.std(ddof=1))
    # ---- routing logic
    R = _decisions(H, ev)
    cut = []
    B = R[(R.taken) & (R.nS > 0) & (R.nP > 0) & (R.srv.isin([1, 2]))]
    B = B[B.trig.apply(lambda x: 'dep' in x)]
    cs = np.arange(0.0, 15.0, 0.05)
    for day, g in B.groupby('day'):
        if len(g) < 5:
            continue
        y = (g.cls == 'S').values.astype(int); w = g.wS.values
        err = np.array([((w >= c).astype(int) != y).sum() for c in cs])
        idx = np.where(err == err.min())[0]
        cut.append(float(cs[idx].mean()))
    if not cut:
        cut = [3.0]
    cbar = float(np.median(cut))
    # agent 3: with both classes waiting and longest S >= cutoff -> P(choose S)
    A3 = R[(R.srv == 3) & (R.nS > 0) & (R.nP > 0)]
    A3 = A3[A3.trig.apply(lambda x: 'dep' in x)]
    hi = A3[A3.wS >= cbar]
    p3 = float((hi.cls == 'S').mean()) if len(hi) else 0.5
    # agent 3: only S waiting, agent 3 free -> P(take)
    O = R[(R.nP == 0) & (R.nS > 0) & R.free.apply(lambda f: f == [3])]
    q3 = float(O.taken.mean()) if len(O) else 1.0
    return dict(lamP=lamP.tolist(), lamS=lamS.tolist(), mu=mu, sigma=sig,
                cutoffs=cut, p3=p3, q3=q3)


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, '..', 'data'))
    json.dump(p, open(os.path.join(here, 'params.json'), 'w'), indent=1)
    print(p)
