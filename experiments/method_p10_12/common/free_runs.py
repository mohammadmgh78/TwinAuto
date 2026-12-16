"""What the LLM reviewer sees of the real system and of the model (arm B), P10-P12.

real_data(records, out, P)     events.csv and outputs.csv of the real days (times from the start of the day)
model_results(sim, out, P)     10 runs of 15 days of the submitted model on its own: each day starts empty, the model
                               generates its own arrivals and service times (nothing recorded is given to it)

  python -I free_runs.py <problem.py> <folder with sim/> <out folder> [runs]
"""
import csv
import importlib.util
import math
import os
import sys
import traceback
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import today as td  # noqa: E402

RUNS, DAYS, PERIODS, L, SEED = 10, 15, 16, 30.0, 9090


def _y(v):
    return '' if v is None or math.isnan(float(v)) else round(float(v), 6)


def _open(out):
    out.mkdir(parents=True, exist_ok=True)
    return open(out / 'events.csv', 'w', newline='', encoding='utf8'), \
        open(out / 'outputs.csv', 'w', newline='', encoding='utf8')


def real_data(records, out, P):
    fe, fo = _open(Path(out))
    with fe, fo:
        we, wo = csv.writer(fe), csv.writer(fo)
        we.writerow(['day', 'time', 'event', 'id', 'server'] + ([P.ATTR] if P.ATTR else []))
        wo.writerow(['day', 'period', 'y1', 'y2', 'y3', 'y4'])
        for r in records:
            att = {a['id']: a.get(P.ATTR) for a in r['arrivals']}
            for t, kind, cid, srv in r['log']:
                we.writerow([r['day'] + 1, round(r['period'] * L + t, 6), kind, cid, '' if srv is None else srv]
                            + ([att.get(cid, '') if kind in ('arrive', 'balk') else ''] if P.ATTR else []))
            wo.writerow([r['day'] + 1, r['period'], *[_y(v) for v in r['y']]])


def load(folder):
    folder = Path(folder).resolve()
    os.chdir(folder)
    sys.path.insert(0, str(folder / 'sim'))
    spec = importlib.util.spec_from_file_location('submitted', folder / 'sim' / 'simulator.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.simulate_period


def _shift(end, keys):
    out = {'next_id': end.get('next_id', 0)}
    for k in keys:
        out[k] = [dict(c, arr=c['arr'] - L, q=c.get('q', c['arr']) - L) for c in end.get(k) or []]
    out['servers'] = [None if s is None else dict(s, arr=s['arr'] - L, q=s.get('q', s['arr']) - L)
                      for s in end['servers']]
    return out


def model_results(sim, out, P, runs=RUNS):
    rng = np.random.default_rng(SEED)
    none = {'arrivals': None, 'service': None}
    if getattr(P, 'ABANDON', False):
        none['patience'] = None
    fe, fo = _open(Path(out))
    with fe, fo:
        we, wo = csv.writer(fe), csv.writer(fo)
        we.writerow(['run', 'day', 'time', 'event', 'id', 'server'] + ([P.ATTR] if P.ATTR else []))
        wo.writerow(['run', 'day', 'period', 'y1', 'y2', 'y3', 'y4'])
        for run in range(1, runs + 1):
            for day in range(1, DAYS + 1):
                st = {'next_id': 0, **{k: [] for k in P.STATIONS}, 'servers': [None] * P.N,
                      'today': td.new(day, P.N, getattr(P, 'ABANDON', False) or getattr(P, 'BALK', False))}
                for p in range(PERIODS):
                    st['today']['clock'] = {'day': day, 'period': p, 'minutes': p * L}
                    o = sim(td.copy_state(st, P.STATIONS), p, dict(none), rng, record=True)
                    events = [(float(e[0]), e[1], e[2], e[3]) for e in o['events']]
                    arr = (o.get('inputs') or {}).get('arrivals') or []
                    att = {a['id']: a.get(P.ATTR) for a in arr}
                    for t, kind, cid, srv in events:
                        we.writerow([run, day, round(p * L + t, 6), kind, cid, '' if srv is None else srv]
                                    + ([att.get(cid, '') if kind in ('arrive', 'balk') else ''] if P.ATTR else []))
                    wo.writerow([run, day, p, *[_y(v) for v in o['y']]])
                    nxt = _shift(o['state'], P.STATIONS)
                    nxt['today'] = td.advance(st['today'], st, events, arr, P.ATTR, L)
                    st = nxt


if __name__ == '__main__':
    spec = importlib.util.spec_from_file_location('problem', sys.argv[1])
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    folder, out = Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
    n = int(sys.argv[4]) if len(sys.argv) > 4 else RUNS
    try:
        model_results(load(folder), out, P, n)
    except Exception:
        for f in ('events.csv', 'outputs.csv'):
            (out / f).unlink(missing_ok=True)
        out.mkdir(parents=True, exist_ok=True)
        (out / 'error.txt').write_text('The model could not be run:\n' + traceback.format_exc(limit=-3), encoding='utf8')
        sys.exit(3)
