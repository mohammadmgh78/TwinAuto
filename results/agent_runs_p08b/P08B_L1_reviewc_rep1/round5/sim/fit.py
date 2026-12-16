"""Estimate the input models of the call-centre simulation from a data folder.

Input models (System description, *Input models*):
  - Arrivals: Poisson process per class and half-hour period, rate lambda_{c,p} =
    calls of class c in period p / (days * 30).
  - Service requirements: lognormal, mu and sigma (divisor n) of ln(service).
  - Choice between Standard and Premium (rule 4 of Dispatch): Bernoulli p_1..p_4.
"""
import json
import os
import sys
from collections import Counter

import numpy as np

_PERIOD_MINUTES = 30.0  # half-hour periods
_N_PERIODS = 16  # half-hour periods per day


_W_LOW = 2.0 - 1e-6  # choice window for w (minutes): 2 - tol <= w < 5 - tol
_W_HIGH = 5.0 - 1e-6
_TOL = 1e-6


def _choice_probabilities(records):
    """Input model 4: p_1..p_4, the probability that rule 4 of Dispatch takes the Standard
    caller, estimated from the starts of service in history.jsonl.

    A choice is a start of service at an instant when a Premium and a Standard caller are
    waiting and the longest-waiting Standard caller S* has waited w in [2, 5) minutes.
    Times are absolute (time + 30 * period). Balked callers never join the queue; they are
    the callers listed in `abandonments` of the recorded states. Callers arriving in the last
    recorded period of a day have no balk record, so they count as joined only if they
    start service. If a j has no choices, p_j is the mean over all choices.
    """
    by_day = {}
    for rec in records:
        by_day.setdefault(rec['day'], []).append(rec)

    outcomes = {j: [] for j in range(1, 5)}
    all_outcomes = []
    for recs in by_day.values():
        recs = sorted(recs, key=lambda r: int(r['period']))
        last = int(recs[-1]['period'])
        balked = set()
        started_ids = set()
        arrivals = []  # (abs time, id, cls, period)
        starts = []  # (abs time, id, cls) in list order
        for rec in recs:
            p = int(rec['period'])
            off = _PERIOD_MINUTES * p
            for ab in rec.get('state', {}).get('today', {}).get('abandonments', []):
                balked.add(int(ab[1]))
            for s in rec.get('starts', []):
                started_ids.add(int(s['id']))
                starts.append((float(s['t']) + off, int(s['id']), s['cls']))
            for a in rec.get('arrivals', []):
                arrivals.append((float(a['t']) + off, int(a['id']), a['cls'], p))

        joined = []
        for t, cid, cls, p in arrivals:
            if cid in balked:
                continue
            if p == last and cid not in started_ids:
                continue
            joined.append((t, cid, cls))
        joined.sort(key=lambda x: (x[0], x[1]))

        waiting = {}  # id -> (arrival time, cls) of callers that arrived and have not started
        ptr = 0
        for T, sid, scls in starts:
            while ptr < len(joined) and joined[ptr][0] <= T + _TOL:
                t, cid, cls = joined[ptr]
                waiting[cid] = (t, cls)
                ptr += 1
            n_p = sum(1 for (_, c) in waiting.values() if c == 'P')
            std = [(t, cid) for cid, (t, c) in waiting.items() if c == 'S']
            if n_p >= 1 and std:
                arr_star, _ = min(std)
                w = T - arr_star
                if _W_LOW <= w < _W_HIGH:
                    j = min(n_p, 4)
                    o = 1.0 if scls == 'S' else 0.0
                    outcomes[j].append(o)
                    all_outcomes.append(o)
            waiting.pop(sid, None)

    if not all_outcomes:
        raise ValueError('no choices found in history.jsonl for input model 4')
    overall = float(np.mean(all_outcomes))
    return [float(np.mean(outcomes[j])) if outcomes[j] else overall for j in range(1, 5)]


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(str(data_dir), 'history.jsonl')

    days = set()
    calls = Counter()
    services = []
    records = []

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            records.append(rec)
            days.add(rec['day'])
            for a in rec.get('arrivals', []):
                calls[(a['cls'], int(rec['period']))] += 1
            for s in rec.get('starts', []):
                services.append(float(s['service']))

    p_choice = _choice_probabilities(records)

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days found in ' + path)
    if not services:
        raise ValueError('no service requirements found in history.jsonl under ' + str(data_dir))

    period_minutes = n_days * _PERIOD_MINUTES
    log_s = np.log(np.asarray(services, dtype=float))

    return {
        # lambda_P[p], lambda_S[p] for period p = 0..15, in calls per minute
        'lambda_P': [float(calls[('P', p)]) / period_minutes for p in range(_N_PERIODS)],
        'lambda_S': [float(calls[('S', p)]) / period_minutes for p in range(_N_PERIODS)],
        'mu': float(np.mean(log_s)),
        'sigma': float(np.std(log_s, ddof=0)),
        # p_1..p_4 for rule 4 of Dispatch: probability that the Standard caller S* is taken
        'p_choice': p_choice,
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
