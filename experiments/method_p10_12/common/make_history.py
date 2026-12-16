"""Generate the history of a problem (30 days x 16 periods) from its true simulator.

  python -I common/make_history.py p10 [--out <folder>]      # -> problems/p10/data/history.pkl and a summary
Records: day (0-based), period, state (with today), arrivals, service, log, y, starts.
starts: [{t, server, id, wait, <attr>, service}] in order.
"""
import argparse
import importlib.util
import json
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import today as td  # noqa: E402

DAYS, PERIODS, L = 30, 16, 30.0


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def starts_of(o, state, keys, attr):
    att = {a['id']: a.get(attr) for a in o['inputs']['arrivals']}
    for k in keys:
        for c in state[k]:
            att[c['id']] = c.get(attr)
    for s in state['servers']:
        if s is not None:
            att[s['id']] = s.get(attr)
    q = {}
    for k in keys:
        for c in state[k]:
            q[c['id']] = c['q']
    ptr = {k: 0 for k in o['inputs']['service']}
    out = []
    for t, kind, jid, srv in o['events']:
        if kind == 'arrive':
            q[jid] = t
        elif kind == 'depart':
            q[jid] = t
        elif kind == 'start':
            k = str(srv)
            row = {'t': t, 'server': srv, 'id': jid, 'wait': t - q[jid]}
            if attr:
                row[attr] = att[jid]
            row['service'] = o['inputs']['service'][k][ptr[k]]
            out.append(row)
            ptr[k] += 1
    return out


def hangups_of(o, state, keys, attr):
    """The jobs that abandoned in the period: {t, id, attribute, wait (from arrival)}."""
    arr, att = {}, {a['id']: a.get(attr) for a in o['inputs']['arrivals']}
    for k in keys:
        for c in state[k]:
            arr[c['id']] = c['arr']
            att[c['id']] = c.get(attr)
    out = []
    for t, kind, jid, srv in o['events']:
        if kind == 'arrive':
            arr[jid] = t
        elif kind == 'abandon':
            row = {'t': t, 'id': jid}
            if attr:
                row[attr] = att.get(jid)
            row['wait'] = t - arr[jid]
            out.append(row)
    return out


def generate(prob, sim, seed, days=DAYS):
    rng = np.random.default_rng(seed)
    recs = []
    for day in range(days):
        st = {'next_id': 0, **{k: [] for k in prob.STATIONS}, 'servers': [None] * prob.N,
              'today': td.new(day + 1, prob.N, getattr(prob, 'ABANDON', False))}
        for p in range(PERIODS):
            st['today']['clock'] = {'day': day + 1, 'period': p, 'minutes': p * L}
            o = sim.simulate_period(td.copy_state(st, prob.STATIONS), p, {'arrivals': None, 'service': None}, rng,
                                    record=True)
            rec = {'day': day, 'period': p, 'state': td.copy_state(st, prob.STATIONS),
                   'arrivals': o['inputs']['arrivals'], 'service': o['inputs']['service'],
                   'log': [tuple(e) for e in o['events']], 'y': tuple(o['y']),
                   'starts': starts_of(o, st, prob.STATIONS, prob.ATTR)}
            if getattr(prob, 'ABANDON', False):
                rec['patience'] = dict(o['inputs']['patience'])      # for the test only: who abandoned, after how long
                rec['hangups'] = hangups_of(o, st, prob.STATIONS, prob.ATTR)
            recs.append(rec)
            nxt = td.shift_state(o['state'], L, prob.STATIONS)
            nxt['today'] = td.advance(st['today'], st, o['events'], o['inputs']['arrivals'], prob.ATTR, L)
            st = nxt
    return recs


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('problem')
    ap.add_argument('--config', default='{}')
    a = ap.parse_args()
    pdir = HERE.parent / 'problems' / a.problem
    prob = load('problem', pdir / 'problem.py')
    h = pdir / 'harness'
    (h / 'config.json').write_text(a.config)
    (h / 'params.json').write_text(json.dumps(prob.TRUE_PARAMS))
    sim = load('truesim', h / 'simulator.py')
    recs = generate(prob, sim, prob.SEED)
    (h / 'config.json').unlink()
    (h / 'params.json').unlink()
    (pdir / 'data').mkdir(exist_ok=True)
    data = {'repair': [r for r in recs if r['day'] < 15], 'certify': [r for r in recs if r['day'] >= 15]}
    with open(pdir / 'data' / 'history.pkl', 'wb') as f:
        pickle.dump(data, f)
    y = np.array([r['y'] for r in recs], float)
    print(a.problem, 'records', len(recs), 'events', sum(len(r['log']) for r in recs))
    print('mean y', np.nanmean(y, 0).round(3), 'nan share', np.isnan(y).mean(0).round(3))
    by_p = np.array([np.nanmean(y[[i for i, r in enumerate(recs) if r['period'] == p]], 0) for p in range(16)])
    print('y by period\n', by_p.round(2))
