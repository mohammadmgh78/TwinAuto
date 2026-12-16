"""P10 true simulator (written by us, not by an agent): repair shop with three technicians and three job types.

With an empty config.json it is the true system:
  - jobs of type A, B, C arrive by a Poisson process with a rate per half-hour period; type probabilities fixed;
  - one queue; a technician takes the type-C job that has waited longest, else the job that has waited longest, among
    the jobs it is qualified for: technician 1 does A and C, technician 2 does B and C, technician 3 does all types;
  - after every event, free technicians are offered jobs in the order 1, 2, 3 (so technician 3 takes a job only when
    no free specialist is qualified for it);
  - BREAKS: when a technician finishes a job and has worked without a gap for 60 minutes or more (since it last
    started work after being idle), it takes a 15-minute break and starts nothing until the break is over;
  - service lognormal by job type (mean A 8, B 12, C 6, CV 0.5); technician 3 on type B: mean 20, CV 1.0.
Config keys (the planted errors, both true in the documents):
  no_breaks      technicians never take breaks
  type_service   service depends on the job type only (fit.py pools the technicians)
Input-model switches (2026-12-09, for the staged procedure; default = truth):
  service_group  'server_type' (truth) or 'type' (= type_service)
  type_mix       'fitted' (truth: the type shares fitted from the data) or 'equal' (each type 1/3)
Outputs per period: y1 mean wait of the jobs that start; y2 share of them started by technician 3; y3 share of them
that waited more than 15 minutes; y4 time-average number of jobs waiting.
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
STREAK, BREAK, LONG = 60.0, 15.0, 15.0
TOL = 1e-9


def _ln(p, j, job):
    t = job['type']
    if CFG.get('type_service') or CFG.get('service_group') == 'type':
        return p['svc_type'][t]
    return p['svc'][str(j)][t]


def _residual_ln(mu, sg, e, rng):
    if e <= 0:
        return float(rng.lognormal(mu, sg))
    lo = ndtr((math.log(e) - mu) / sg)
    u = min(lo + (1 - lo) * rng.random(), 1 - 1e-15)
    return max(math.exp(mu + sg * float(ndtri(u))) - e, 0.0)


class Ctx:
    def __init__(self, state, t_start, prob):
        today = state.get('today') or {'starts': [], 'completions': []}
        self.spell, self.last, self.brk = [None] * 3, [None] * 3, [None] * 3
        for j in range(3):
            h = netsim.server_history(today, j + 1)
            done = [x for x in h if x[1] is not None]
            if done:
                self.last[j] = done[-1][1]
            # the spell of work that contains the latest job (a new spell starts after any idle time)
            if h:
                k = len(h) - 1
                sp = h[k][0]
                while k > 0 and h[k - 1][1] is not None and abs(h[k][0] - h[k - 1][1]) < 1e-6:
                    k -= 1
                    sp = h[k][0]
                self.spell[j] = sp
                busy = h[-1][1] is None
                if not busy and not CFG.get('no_breaks') and h[-1][1] - sp >= STREAK - TOL:
                    self.brk[j] = h[-1][1] + BREAK

    def can_start(self, j, now, sim):
        return self.brk[j] is None or now >= self.brk[j] - 1e-6

    def on_start(self, j, now):
        if self.last[j] is None or now > self.last[j] + 1e-6:
            self.spell[j] = now

    def on_complete(self, j, now):
        self.last[j] = now
        self.brk[j] = None
        if not CFG.get('no_breaks') and self.spell[j] is not None and now - self.spell[j] >= STREAK - TOL:
            self.brk[j] = now + BREAK
            return self.brk[j]
        return None

    def wakes(self, now, sim):
        return [b for b in self.brk if b is not None and b > now]


class Problem:
    N = 3
    STATIONS = ('queue',)
    STATION_OF = (0, 0, 0)
    NEXT = {0: None}
    ELIG = {1: 'AC', 2: 'BC', 3: 'ABC'}
    Ctx = Ctx

    @staticmethod
    def eligible(j, job):
        return job['type'] in Problem.ELIG[j]

    @staticmethod
    def rank(s, job, now):
        return (0 if job['type'] == 'C' else 1, job['q'], job['id'])

    @staticmethod
    def draw_service(j, job, p, rng):
        mu, sg = _ln(p, j, job)
        return float(rng.lognormal(mu, sg))

    @staticmethod
    def residual(j, job, e, p, rng):
        mu, sg = _ln(p, j, job)
        return _residual_ln(mu, sg, e, rng)

    @staticmethod
    def gen_arrivals(period, t0, t1, p, rng, next_id):
        out, t, rate = [], t0, p['rates'][period]
        types, probs = list(p['p_type']), list(p['p_type'].values())
        if CFG.get('type_mix') == 'equal':
            probs = [1.0 / len(types)] * len(types)
        while rate > 0:
            t += rng.exponential(1.0 / rate)
            if t >= t1:
                break
            next_id += 1
            out.append({'t': t, 'id': next_id, 'type': types[int(rng.choice(len(types), p=probs))]})
        return out

    @staticmethod
    def outputs(sim):
        w = [s[3] for s in sim.starts]
        nan = float('nan')
        L = sim.t_stop - sim.t_start
        if not w:
            return (nan, nan, nan, sim.area[0] / L)
        return (float(np.mean(w)), sum(s[1] == 3 for s in sim.starts) / len(w), float(np.mean([x > LONG for x in w])),
                sim.area[0] / L)


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=30.0, record=False):
    return netsim.simulate(Problem, state, period, fixed, rng, params or _PARAMS, t_start, t_stop, record)
