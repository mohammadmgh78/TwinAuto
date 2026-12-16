"""What the LLM reviewer sees of the real system and of the model (arm B).

real_data(records, out)        events.csv and outputs.csv of the real days, customers numbered within each day
model_results(sim, out)        10 runs of 15 days of the submitted model on its own: each day starts empty, the model
                               generates its own arrivals and service times (nothing recorded is given to it)

  python -I free_runs.py <folder with sim/> <out folder> [runs]      # runs the model in this process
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

RUNS, DAYS, PERIODS, L, SEED = 10, 15, 16, 30.0, 8080


class DayIds:
    """Customer numbers within the day, from the ids used within a period."""

    def __init__(self):
        self.n, self.local = 0, {}

    def event(self, kind, cid):
        if kind == 'arrive':
            self.n += 1
            self.local[cid] = self.n
        return self.local[cid]

    def next_period(self, queue_ids, server_ids):
        q = [self.local[i] for i in queue_ids]
        s = [None if i is None else self.local[i] for i in server_ids]
        self.local = {-(i + 1): x for i, x in enumerate(q)}
        self.local.update({-(100 + j): x for j, x in enumerate(s) if x is not None})


def _y(v):
    return '' if v is None or math.isnan(float(v)) else round(float(v), 6)


def _open(out):
    out.mkdir(parents=True, exist_ok=True)
    return open(out / 'events.csv', 'w', newline='', encoding='utf8'), \
        open(out / 'outputs.csv', 'w', newline='', encoding='utf8')


def real_data(records, out):
    fe, fo = _open(Path(out))
    with fe, fo:
        we, wo = csv.writer(fe), csv.writer(fo)
        we.writerow(['day', 'time', 'event', 'customer', 'type', 'agent'])
        wo.writerow(['day', 'period', 'y1', 'y2', 'y3', 'y4'])
        day, ids = None, None
        for r in records:
            if r['day'] != day:
                day, ids = r['day'], DayIds()
            queue, servers = list(range(-1, -1 - len(r['state']['queue']), -1)), \
                [None if s is None else -(100 + j) for j, s in enumerate(r['state']['servers'])]
            for t, kind, cid, srv, cls in r['log']:
                we.writerow([day + 1, round(r['period'] * L + t, 6), kind, ids.event(kind, cid), cls,
                             '' if srv is None else srv + 1])
                if kind == 'arrive':
                    queue.append(cid)
                elif kind == 'start':
                    queue.remove(cid)
                    servers[srv] = cid
                elif kind == 'hangup':
                    queue.remove(cid)
                else:
                    servers[srv] = None
            ids.next_period(queue, servers)
            wo.writerow([day + 1, r['period'], *[_y(v) for v in r['y']]])


def load(folder):
    folder = Path(folder).resolve()
    os.chdir(folder)
    sys.path.insert(0, str(folder / 'sim'))
    spec = importlib.util.spec_from_file_location('submitted', folder / 'sim' / 'simulator.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.simulate_period


def model_results(sim, out, runs=RUNS):
    rng = np.random.default_rng(SEED)
    none = {'arrivals_premium': None, 'arrivals_standard': None, 'service': None, 'patience': None}
    fe, fo = _open(Path(out))
    with fe, fo:
        we, wo = csv.writer(fe), csv.writer(fo)
        we.writerow(['run', 'day', 'time', 'event', 'customer', 'type', 'agent'])
        wo.writerow(['run', 'day', 'period', 'y1', 'y2', 'y3', 'y4'])
        for run in range(1, runs + 1):
            for day in range(1, DAYS + 1):
                st, ids = {'queue': [], 'servers': [None] * 3, 'today': td.new(day)}, DayIds()
                for p in range(PERIODS):
                    o = sim(td.copy_state(st), p, dict(none), rng, record=True)
                    events = [(float(t), k, c, a, cls) for t, k, c, a, cls in o['events']]
                    for t, kind, cid, agent, cls in events:
                        we.writerow([run, day, round(p * L + t, 6), kind, ids.event(kind, cid), cls,
                                     '' if agent is None else agent])
                    wo.writerow([run, day, p, *[_y(v) for v in o['y']]])
                    e = o['state']
                    ids.next_period(e['ids']['queue'], e['ids']['servers'])
                    st = {'queue': [{'arr': c['arr'] - L, 'cls': c['cls']} for c in e['queue']],
                          'servers': [None if s is None else {'arr': s['arr'] - L, 'cls': s['cls'],
                                                              'elapsed': s['elapsed'], 'total': s['total']}
                                      for s in e['servers']],
                          'today': td.advance(st['today'], st, events)}


if __name__ == '__main__':
    folder, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    n = int(sys.argv[3]) if len(sys.argv) > 3 else RUNS
    try:
        model_results(load(folder), out, n)
    except Exception:
        for f in ('events.csv', 'outputs.csv'):
            (out / f).unlink(missing_ok=True)
        out.mkdir(parents=True, exist_ok=True)
        (out / 'error.txt').write_text('The model could not be run:\n' + traceback.format_exc(limit=1), encoding='utf8')
        sys.exit(3)
