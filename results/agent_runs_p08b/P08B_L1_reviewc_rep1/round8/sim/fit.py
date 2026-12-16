"""Estimate the input models of the call-centre simulation from a data folder.

Input models (System description, *Input models*):
  - Arrivals: gamma-mixed Poisson process per class and half-hour period, rate
    lambda_{c,p} = calls of class c in period p / (days * 30), mixing shape k_{c,p}
    from the variance of the daily counts (None = infinite = plain Poisson).
  - Service requirements: lognormal, mu and sigma (divisor n) of ln(service).
  - Patience of Standard callers: uniform on [a, b], bounds fitted from the queue
    replayed from the arrivals and starts entries (input model 4).
"""
import json
import math
import os
import sys
from collections import Counter

import numpy as np

_PERIOD_MINUTES = 30.0  # half-hour periods
_N_PERIODS = 16  # half-hour periods per day
_THRESHOLD = {'P': 8, 'S': 5}  # balk thresholds: queue length at arrival (Arrivals and balking)


def _fit_patience(day_recs):
    """Fit the patience bounds a, b of Standard callers (input model 4).

    Each day is replayed in time order from the arrivals and starts entries. A caller
    balks (never joins) if the queue holds at least its threshold at its arrival; the
    queue holds the callers who joined and have not started. At one instant, the call
    ends (starts with wait > 0) come before the arrivals, and starts with wait 0 come
    after them; starts at one instant are taken in the order of the starts list."""
    a_min = None  # smallest w of a Standard start while a Premium caller is waiting
    b_max = None  # largest w of a Premium start while a Standard caller is waiting

    for day in day_recs:
        recs = sorted(day_recs[day], key=lambda r: int(r['period']))
        arrivals = []
        starts = []
        for rec in recs:
            base = _PERIOD_MINUTES * int(rec['period'])
            for x in rec.get('arrivals', []):
                arrivals.append((base + float(x['t']), int(x['id']), x['cls']))
            for s in rec.get('starts', []):
                starts.append((base + float(s['t']), int(s['id']), s['cls']))

        arr_time = {cid: t for t, cid, _ in arrivals}
        # (time, group, order, kind, id, cls): arrivals group 1 ordered by id;
        # starts group 0 (wait > 0) or 2 (wait 0), ordered by their position in the list
        events = [(t, 1, cid, 'arr', cid, cls) for t, cid, cls in arrivals]
        for idx, (t, cid, cls) in enumerate(starts):
            wait_zero = cid in arr_time and abs(t - arr_time[cid]) < 1e-9
            events.append((t, 2 if wait_zero else 0, idx, 'start', cid, cls))
        events.sort(key=lambda e: (e[0], e[1], e[2]))

        waiting = {}  # id -> (arrival time, cls) of callers who joined and have not started
        for t, _, _, kind, cid, cls in events:
            if kind == 'arr':
                if len(waiting) >= _THRESHOLD[cls]:
                    continue  # balked: never joins the queue
                waiting[cid] = (t, cls)
                continue
            if cid not in waiting:
                continue
            arr, _ = waiting[cid]
            if cls == 'S':
                if any(c == 'P' for _, c in waiting.values()):
                    w = t - arr
                    a_min = w if a_min is None else min(a_min, w)
            else:
                std = [(ta, i) for i, (ta, c) in waiting.items() if c == 'S']
                if std:
                    w = t - min(std)[0]  # S* = Standard caller waiting longest
                    b_max = w if b_max is None else max(b_max, w)
            del waiting[cid]

    if a_min is None or b_max is None:
        raise ValueError('cannot fit patience bounds: no qualifying starts in history.jsonl')
    a = math.floor(a_min * 10.0 + 1e-9) / 10.0  # rounded down to 0.1 minute
    b = math.ceil(b_max * 10.0 - 1e-9) / 10.0  # rounded up to 0.1 minute
    return a, b


def _fit_shapes(day_calls, days):
    """Gamma shapes k_{c,p} of the arrival mixing (input model 1).

    For each class c and period p, m and v are the mean and sample variance (divisor n - 1)
    of the daily call counts over the distinct days (days with no call count as 0).
    k = m^2 / (v - m) if v > m, else infinite, stored as None."""
    n = len(days)
    shapes = {}
    for cls in ('P', 'S'):
        ks = []
        for p in range(_N_PERIODS):
            if n < 2:
                ks.append(None)  # variance undefined with one day: plain Poisson
                continue
            xs = np.asarray([day_calls[(d, cls, p)] for d in days], dtype=float)
            m = float(xs.mean())
            v = float(xs.var(ddof=1))
            ks.append(m * m / (v - m) if v > m else None)
        shapes[cls] = ks
    return shapes


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), 'history.jsonl')

    days = set()
    day_recs = {}
    calls = Counter()
    day_calls = Counter()  # (day, cls, period) -> number of calls that day
    services = []

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec['day'])
            day_recs.setdefault(rec['day'], []).append(rec)
            for a in rec.get('arrivals', []):
                calls[(a['cls'], int(rec['period']))] += 1
                day_calls[(rec['day'], a['cls'], int(rec['period']))] += 1
            for s in rec.get('starts', []):
                services.append(float(s['service']))

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days found in ' + path)
    if not services:
        raise ValueError('no service requirements found in history.jsonl under ' + str(data_dir))

    period_minutes = n_days * _PERIOD_MINUTES
    log_s = np.log(np.asarray(services, dtype=float))
    patience_a, patience_b = _fit_patience(day_recs)
    shapes = _fit_shapes(day_calls, days)

    return {
        # Arrival mixing shapes k_{c,p} (input model 1); None = infinite (plain Poisson)
        'k_P': shapes['P'],
        'k_S': shapes['S'],
        # Standard patience T ~ uniform on [patience_a, patience_b] minutes (input model 4)
        'patience_a': float(patience_a),
        'patience_b': float(patience_b),
        # lambda_P[p], lambda_S[p] for period p = 0..15, in calls per minute
        'lambda_P': [float(calls[('P', p)]) / period_minutes for p in range(_N_PERIODS)],
        'lambda_S': [float(calls[('S', p)]) / period_minutes for p in range(_N_PERIODS)],
        'mu': float(np.mean(log_s)),
        'sigma': float(np.std(log_s, ddof=0)),
        'n_days': int(n_days),
        'n_calls': {c: int(sum(v for (cc, _), v in calls.items() if cc == c)) for c in ('P', 'S')},
        'n_service': int(len(services)),
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'data')
    params = fit(data_dir)
    with open(os.path.join(here, 'params.json'), 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
