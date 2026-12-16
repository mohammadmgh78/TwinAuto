"""P1 (balking version) true simulator, written by us: call centre with Premium (P) and Standard (S) callers.

With an empty config.json it is the true system:
  - Premium and Standard callers arrive by independent Poisson processes with a rate per class and half-hour period;
  - BALKING: an arriving caller leaves at once (event 'balk') if 8 or more (Premium) / 5 or more (Standard) callers
    are waiting;
  - after every event, free agents are offered callers in the order agent 1, 2, 3; an agent takes the Standard caller
    who has waited longest if that caller has waited at least c minutes, else the Premium caller who has waited
    longest, else the Standard caller who has waited longest; c = 2 if a Standard caller balked in the last 10
    minutes, else c = 5;
  - service lognormal with CV 0.5, mean 4 for Premium and 2.5 for Standard callers, at every agent.
Config keys:
  fixed_cutoff     (logic error) c = 5 always
  service_group    'cls' (truth), 'pooled' (input error: one law for both classes), 'server', 'period'
  rates            'period' (truth), 'flat' (input error: one rate per class for the whole day)
Outputs per period: y1, y2 = mean wait of the Premium / Standard callers who start service; y3, y4 = share of the
Premium / Standard callers arriving in the period who balked.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.special import ndtr, ndtri

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import netsim  # noqa: E402

CFG = json.loads((HERE / 'config.json').read_text()) if (HERE / 'config.json').exists() else {}
_PARAMS = json.loads((HERE / 'params.json').read_text()) if (HERE / 'params.json').exists() else None
CUT_HIGH, CUT_LOW, WINDOW = 5.0, 2.0, 10.0
BALK_AT = {'P': 8, 'S': 5}
_NOW = {'period': 0}


class Ctx:
    def __init__(self, state, t_start, prob):
        hs = [r[0] for r in (state.get('today') or {}).get('abandonments', []) if r[2] == 'S']
        self.last_s = hs[-1] if hs else None          # time of the latest Standard balk

    def cutoff(self, now):
        if CFG.get('fixed_cutoff'):
            return CUT_HIGH
        return CUT_LOW if self.last_s is not None and now - self.last_s <= WINDOW + 1e-9 else CUT_HIGH

    def can_start(self, j, now, sim):
        return True

    def on_start(self, j, now):
        pass

    def on_complete(self, j, now):
        return None

    def on_abandon(self, job, now):                   # called for a balk
        if job['cls'] == 'S':
            self.last_s = now

    def wakes(self, now, sim):
        return []


def _ln(p, j, job):
    g = CFG.get('service_group', 'cls')
    if g == 'pooled':
        return p['svc_pooled']
    if g == 'server':
        return p['svc_server'][str(j)]
    if g == 'period':
        return p['svc_period'][_NOW['period']]
    return p['svc_cls'][job['cls']]


class Problem:
    N = 3
    STATIONS = ('queue',)
    STATION_OF = (0, 0, 0)
    NEXT = {0: None}
    ABANDON = False
    RANK_CTX = True
    Ctx = Ctx

    @staticmethod
    def eligible(j, job):
        return True

    @staticmethod
    def balks(job, waiting, now):
        return waiting >= BALK_AT[job['cls']]

    @staticmethod
    def rank(s, job, now, ctx):
        if job['cls'] == 'S':
            return (0 if now - job['q'] >= ctx.cutoff(now) - 1e-9 else 2, job['q'], job['id'])
        return (1, job['q'], job['id'])

    @staticmethod
    def draw_service(j, job, p, rng):
        mu, sg = _ln(p, j, job)
        return float(rng.lognormal(mu, sg))

    @staticmethod
    def residual(j, job, e, p, rng):
        mu, sg = _ln(p, j, job)
        if e <= 0:
            return float(rng.lognormal(mu, sg))
        lo = ndtr((math.log(e) - mu) / sg)
        u = min(lo + (1 - lo) * rng.random(), 1 - 1e-15)
        return max(math.exp(mu + sg * float(ndtri(u))) - e, 0.0)

    @staticmethod
    def gen_arrivals(period, t0, t1, p, rng, next_id):
        arr = []
        for cls, key in (('P', 'rates_p'), ('S', 'rates_s')):
            rate = p['rate_flat'][cls] if CFG.get('rates') == 'flat' else p[key][period]
            t = t0
            while rate > 0:
                t += rng.exponential(1.0 / rate)
                if t >= t1:
                    break
                arr.append((t, cls))
        out = []
        for t, cls in sorted(arr):
            next_id += 1
            out.append({'t': t, 'id': next_id, 'cls': cls})
        return out

    @staticmethod
    def outputs(sim):
        nan = float('nan')
        w = {c: [s[3] for s in sim.starts if s[2]['cls'] == c] for c in 'PS'}
        n = {c: sum(1 for a in sim.arrivals_used if a['cls'] == c and a['t'] >= sim.t_start) for c in 'PS'}
        b = {c: sum(1 for _, j in sim.balked if j['cls'] == c) for c in 'PS'}
        y = [float(np.mean(w[c])) if w[c] else nan for c in 'PS']
        y += [b[c] / n[c] if n[c] else nan for c in 'PS']
        return tuple(y)


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=30.0, record=False):
    _NOW['period'] = period
    return netsim.simulate(Problem, state, period, fixed, rng, params or _PARAMS, t_start, t_stop, record)
