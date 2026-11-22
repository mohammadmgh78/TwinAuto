"""Estimate input models and logic parameters for the call-center simulator."""
import json, os
import numpy as np
import pandas as pd

NPER = 16


def _load(data_dir):
    H = [json.loads(l) for l in open(os.path.join(data_dir, 'history.jsonl'))]
    ev = pd.read_csv(os.path.join(data_dir, 'events.csv')).rename(columns={'class': 'cls'})
    return H, ev


def _decisions(H, ev):
    """Reconstruct every service-start decision: (day, period, server, chosen cls, chosen rank in class,
    waits of waiting S (oldest first), waits of waiting P)."""
    Hd = {(h['day'], h['period']): h for h in H}
    out = []
    for (d, p), g in ev.groupby(['day', 'period'], sort=True):
        h = Hd.get((d, p))
        if h is None:
            continue
        q = {}
        for i, c in enumerate(h['state']['queue']):
            q[-(i + 1)] = (c['arr'], c['cls'])
        for r in g.itertuples(index=False):
            if r.event == 'arrive':
                q[r.customer] = (r.time, r.cls)
            elif r.event == 'start':
                if r.customer not in q:
                    continue
                t = r.time
                ch = q[r.customer]
                S = sorted([(v[0], k) for k, v in q.items() if v[1] == 'S'])
                P = sorted([(v[0], k) for k, v in q.items() if v[1] == 'P'])
                lst = S if ch[1] == 'S' else P
                rank = [k for _, k in lst].index(r.customer)
                out.append(dict(day=d, period=p, server=int(r.server), cls=ch[1], rank=rank,
                                Sw=[t - a for a, _ in S], Pw=[t - a for a, _ in P], t=t))
                del q[r.customer]
    return out


def _agent3_accept(H, ev):
    """Per period: how often agent 3 (sole idle agent) accepts an arriving Standard customer."""
    acc = np.zeros(NPER); tot = np.zeros(NPER)
    Hd = {(h['day'], h['period']): h for h in H}
    for (d, p), g in ev.groupby(['day', 'period'], sort=True):
        h = Hd.get((d, p))
        if h is None:
            continue
        busy = {i + 1: (s is not None) for i, s in enumerate(h['state']['servers'])}
        pending = {}  # S arrivals while only agent 3 idle -> resolved when started
        rows = list(g.itertuples(index=False))
        for i, r in enumerate(rows):
            cls = r.cls
            if r.event == 'depart':
                busy[int(r.server)] = False
            elif r.event == 'start':
                busy[int(r.server)] = True
            elif r.event == 'arrive' and cls == 'S':
                if busy[1] and busy[2] and not busy[3]:
                    # immediate start by agent 3?
                    imm = False
                    for r2 in rows[i + 1:i + 3]:
                        if r2.event == 'start' and r2.customer == r.customer and abs(r2.time - r.time) < 1e-9:
                            imm = int(r2.server) == 3
                    tot[p] += 1; acc[p] += imm
    return acc, tot


def fit(data_dir):
    H, ev = _load(data_dir)
    # ---- arrivals: piecewise-constant Poisson rates per period and class
    nP = np.zeros(NPER); nS = np.zeros(NPER); cnt = np.zeros(NPER)
    for h in H:
        p = h['period']
        nP[p] += len(h['arrivals_premium']); nS[p] += len(h['arrivals_standard']); cnt[p] += 1
    cnt = np.maximum(cnt, 1)
    lamP = (nP / cnt / 30.0).tolist(); lamS = (nS / cnt / 30.0).tolist()
    # ---- service: lognormal, common to both classes
    sv = np.concatenate([np.asarray(h['service'], float) for h in H if h['service']])
    ls = np.log(sv[sv > 0])
    mu, sigma = float(ls.mean()), float(ls.std(ddof=1))

    # ---- logic
    dec = _decisions(H, ev)
    # agent 3 restricted ("reserved") periods: low acceptance of Standard arrivals
    acc, tot = _agent3_accept(H, ev)
    rate = np.where(tot > 0, acc / np.maximum(tot, 1), 1.0)
    reserved = [int(p) for p in range(NPER) if tot[p] >= 3 and rate[p] < 0.7]
    q = float(acc[reserved].sum() / max(tot[reserved].sum(), 1)) if reserved else 1.0

    # random choice among Standard customers: P(chosen != oldest) = r*(1-1/n)
    num = 0.0; den = 0.0
    for x in dec:
        if x['cls'] == 'S' and len(x['Sw']) >= 2 and x['server'] != 3:
            num += x['rank'] > 0; den += 1 - 1.0 / len(x['Sw'])
    r_rand = float(min(1.0, num / den)) if den > 0 else 0.0

    # per-day cutoff: maximise agreement of class choice (agents 1,2, both classes waiting)
    cs = np.arange(0.0, 20.01, 0.25)
    day_c = {}
    for d in sorted(set(x['day'] for x in dec)):
        B = [x for x in dec if x['day'] == d and x['Sw'] and x['Pw'] and x['server'] != 3]
        if len(B) < 5:
            continue
        mS = np.array([x['Sw'][0] for x in B]); isS = np.array([x['cls'] == 'S' for x in B])
        score = [np.mean((mS >= c) == isS) for c in cs]
        best = np.flatnonzero(np.isclose(score, max(score)))
        day_c[int(d)] = float(np.median(cs[best]))
    base = dict(lamP=lamP, lamS=lamS, svc_mu=mu, svc_sigma=sigma,
                reserved_periods=reserved, agent3_q=q, s_random=r_rand)
    # refine per-day cutoff by matching the recorded outputs when replaying the day's periods
    # with their historical inputs (the cutoff differs from day to day)
    day_cy = _cutoff_by_outputs(H, base)
    cut = sorted(day_cy.values()) if day_cy else (sorted(day_c.values()) if day_c else [3.0])
    base.update(cutoffs=cut, day_cutoff=day_cy, day_cutoff_decisions=day_c)
    return base


def _cutoff_by_outputs(H, base, grid=None, reps=3):
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    from simulator import simulate_period
    grid = grid if grid is not None else [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14]
    days = sorted(set(h['day'] for h in H))
    res = {}
    for d in days:
        Hd = [h for h in H if h['day'] == d]
        errs = []
        for c in grid:
            prm = dict(base, cutoffs=[float(c)])
            rng = np.random.default_rng(12345)
            e = 0.0; n = 0
            for h in Hd:
                fx = dict(arrivals_premium=h['arrivals_premium'], arrivals_standard=h['arrivals_standard'],
                          service=h['service'])
                for _ in range(reps):
                    y = simulate_period(h['state'], h['period'], fx, rng, prm)['y']
                    for yy, o in ((y[0], h['y1']), (y[1], h['y2'])):
                        if o is None or yy != yy or o != o:
                            continue
                        e += abs(yy - o); n += 1
            errs.append(e / max(n, 1))
        res[int(d)] = float(grid[int(np.argmin(errs))])
    return res


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, '..', 'data'))
    json.dump(p, open(os.path.join(here, 'params.json'), 'w'), indent=1)
    print(json.dumps(p, indent=1))
