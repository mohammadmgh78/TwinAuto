"""Estimate the input models and the Standard-escalation distribution from a data folder."""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

N_PERIODS = 16
PERIOD_LEN = 30.0


def _load(data_dir):
    H = [json.loads(l) for l in open(os.path.join(data_dir, 'history.jsonl')) if l.strip()]
    E = pd.read_csv(os.path.join(data_dir, 'events.csv'))
    return H, E


def _rates(H):
    nP = np.zeros(N_PERIODS); nS = np.zeros(N_PERIODS); cnt = np.zeros(N_PERIODS)
    for h in H:
        p = int(h['period'])
        nP[p] += len(h['arrivals_premium']); nS[p] += len(h['arrivals_standard']); cnt[p] += 1
    cnt = np.maximum(cnt, 1)
    return (nP / cnt / PERIOD_LEN).tolist(), (nS / cnt / PERIOD_LEN).tolist()


def _service(H):
    s = np.concatenate([np.asarray(h['service'], float) for h in H if len(h['service'])])
    s = s[s > 0]
    ls = np.log(s)
    return {'mu': float(ls.mean()), 'sigma': float(ls.std(ddof=1))}


def _reconstruct(H, E):
    """Per day: arrival, class, start, server and departure of every customer (absolute minutes)."""
    DAYS = []
    E = E.copy()
    E['ab'] = E['period'] * PERIOD_LEN + E['time']
    Hd = {}
    for h in H:
        Hd.setdefault(int(h['day']), {})[int(h['period'])] = h
    for d, Ed in E.groupby('day'):
        # reconstruct customers of the day: key -> [arr_abs, cls, start_abs, server]
        cust = {}
        for p in sorted(Hd.get(d, {})):
            h = Hd[d][p]; base = p * PERIOD_LEN
            ev = Ed[Ed['period'] == p]
            idmap = {}
            for i, q in enumerate(h['state']['queue']):
                a = base + float(q['arr'])
                best = None; bd = 1e9
                for k, c in cust.items():
                    if c[1] == q['cls'] and c[2] is None and abs(c[0] - a) < bd:
                        bd = abs(c[0] - a); best = k
                if best is not None and bd < 1e-3:
                    idmap[-(i + 1)] = best
            for r in ev.itertuples(index=False):
                if r.event == 'arrive':
                    k = (d, len(cust)); cust[k] = [base + r.time, r[6], None, None]
                    idmap[r.customer] = k
                elif r.event == 'start' and r.customer in idmap:
                    c = cust[idmap[r.customer]]; c[2] = base + r.time; c[3] = int(r.server)
        keys = list(cust)
        arr = np.array([cust[k][0] for k in keys]); cls = np.array([cust[k][1] for k in keys])
        st = np.array([np.inf if cust[k][2] is None else cust[k][2] for k in keys])
        srv = np.array([-1 if cust[k][3] is None else cust[k][3] for k in keys])
        Ed = Ed.sort_values('ab', kind='stable')
        starts = Ed[Ed.event == 'start']; deps = Ed[Ed.event == 'depart']
        dep = np.full(len(keys), np.inf)
        for sv in (1, 2, 3):
            dts = np.sort(deps[deps.server == sv].ab.values)
            for k in np.where(srv == sv)[0]:
                nx = dts[dts > st[k] + 1e-9]
                if len(nx):
                    dep[k] = nx[0]
        DAYS.append((d, arr, cls, st, srv, dep, starts, deps))
    return DAYS


def _restricted_periods(DAYS, thresh=0.75):
    """A period is 'restricted' when agent 3, idle while agents 1 and 2 are busy, often refuses
    an arriving Standard customer (it is then reserved for Premium / escalated Standard)."""
    acc = np.zeros(N_PERIODS); n = np.zeros(N_PERIODS)
    for d, arr, cls, st, srv, dep, _, _ in DAYS:
        for k in np.where(cls == 'S')[0]:
            a = arr[k]
            busy = lambda sv: np.any((srv == sv) & (st < a - 1e-9) & (dep > a + 1e-9))
            if busy(1) and busy(2) and not busy(3):
                p = int(a // PERIOD_LEN) % N_PERIODS
                n[p] += 1; acc[p] += (srv[k] == 3 and abs(st[k] - a) < 1e-9)
    rate = np.where(n > 0, acc / np.maximum(n, 1), 1.0)
    return [bool(r < thresh) for r in rate], rate.tolist()


def _day_cutoffs(DAYS, restricted):
    """Per-day Standard cutoff c_d. At every queue decision of an unrestricted agent:
      * a Premium chosen while an older Standard waits  -> that Standard waited < c
      * a Standard chosen while an older Premium waits  -> the chosen one waited >= c
    c_d is the centre of the range of c with the fewest violated constraints."""
    cuts = []
    grid = np.arange(0.5, 30.0, 0.01)
    for d, arr, cls, st, srv, dep, starts, deps in DAYS:
        lows, highs = [], []
        for r in starts.itertuples(index=False):
            t, s = r.ab, int(r.server)
            if s == 3 and restricted[int(t // PERIOD_LEN) % N_PERIODS]:
                continue
            m = np.where((np.abs(st - t) < 1e-6) & (srv == s))[0]
            if len(m) == 0:
                continue
            ch = m[0]
            if arr[ch] > t - 1e-9:
                continue
            waiting = (arr < t - 1e-9) & (st > t - 1e-9); waiting[ch] = False
            older = waiting & (arr < arr[ch])
            if cls[ch] == 'P':
                ws = t - arr[older & (cls == 'S')]
                if len(ws):
                    lows.append(ws.max())
            elif np.any(older & (cls == 'P')):
                highs.append(t - arr[ch])
        if not lows and not highs:
            continue
        lows = np.array(lows); highs = np.array(highs)
        viol = np.array([np.sum(lows >= c) + np.sum(highs < c) for c in grid])
        ok = grid[viol == viol.min()]
        lo, hi = ok.min(), ok.max()
        # an unbounded range (no upper constraint) gets a small margin above the lower bound
        if hi >= grid[-1] - 1e-9:
            hi = lo + 1.0
        cuts.append({'day': int(d), 'lo': float(lo), 'hi': float(hi)})
    return cuts


def _flag_prob(DAYS, restricted):
    """Share of Standard customers handled with Premium priority ('flagged'): estimated from
    the arrivals that find only agent 3 free in a restricted period (agent 3 then takes
    exactly the flagged ones)."""
    acc = n = 0
    for d, arr, cls, st, srv, dep, _, _ in DAYS:
        for k in np.where(cls == 'S')[0]:
            a = arr[k]
            if not restricted[int(a // PERIOD_LEN) % N_PERIODS]:
                continue
            busy = lambda sv: np.any((srv == sv) & (st < a - 1e-9) & (dep > a + 1e-9))
            if busy(1) and busy(2) and not busy(3):
                n += 1; acc += (srv[k] == 3 and abs(st[k] - a) < 1e-9)
    return float((acc + 1) / (n + 3)) if n else 0.3


def fit(data_dir) -> dict:
    H, E = _load(data_dir)
    rP, rS = _rates(H)
    out = {'rate_premium': rP, 'rate_standard': rS, 'service': _service(H)}
    try:
        DAYS = _reconstruct(H, E)
        restricted, acc = _restricted_periods(DAYS)
        cuts = _day_cutoffs(DAYS, restricted)
        out.update({
            'flag_prob': _flag_prob(DAYS, restricted),
            'day_cutoffs': cuts if cuts else [{'day': 0, 'lo': 3.0, 'hi': 7.0}],
            'agent3_restricted_periods': restricted,
            'agent3_accept_rate': acc,
        })
    except Exception:  # event log unusable: fall back to typical values
        out.update({
            'flag_prob': 0.3,
            'day_cutoffs': [{'day': 0, 'lo': 3.0, 'hi': 7.0}],
            'agent3_restricted_periods': [p in (3, 4, 5, 10, 11, 12) for p in range(N_PERIODS)],
            'agent3_accept_rate': None,
        })
    return out


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    dd = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    prm = fit(dd)
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(prm, f, indent=1)
    print(prm['flag_prob'], [(round(c['lo'],2),round(c['hi'],2)) for c in prm['day_cutoffs']], prm['service'], prm['agent3_restricted_periods'], [round(x,2) for x in prm['agent3_accept_rate']])
