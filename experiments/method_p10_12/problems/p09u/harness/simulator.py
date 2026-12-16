"""P2 true simulator (written by us, not by an agent): help desk with a back-office agent who helps on the phones.

With an empty config.json it is the true system:
  - callers arrive by a Poisson process with a rate per half-hour period; one queue, first come first served;
  - agents 1 and 2 are always on the phones; agent 3 does back-office work and takes a caller only when 4 or more
    callers are waiting, or within 10 minutes after it finished a call (it stays on the phones that long);
  - after every event, free agents are offered callers in the order agent 1, 2, 3;
  - service lognormal with CV 0.5: mean 3 minutes for agents 1 and 2, mean 6 for agent 3.
Config keys (the planted errors, both true in the documents):
  no_linger       agent 3 takes a caller after finishing a call only at that moment (it leaves at once)
  pooled_service  one lognormal for all agents (fit.py pools them)
Input-model switches (2026-12-09, for the staged procedure; default = truth):
  service_group   'server' (truth) or 'pooled' (= pooled_service)
  rates           'period' (truth) or 'flat' (one rate for the whole day)
Outputs per period: y1 mean wait of the calls that start; y2 share of them started by agent 3; y3 share of them that
waited more than 2 minutes; y4 time-average number of callers waiting.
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
LINGER, JOIN, LONG = 10.0, 4, 2.0


def _ln(p, j):
    pooled = CFG.get('pooled_service') or CFG.get('service_group') == 'pooled'
    return p['svc_pooled'] if pooled else p['svc'][str(j)]


class Ctx:
    def __init__(self, state, t_start, prob):
        done3 = [r[0] for r in (state.get('today') or {}).get('completions', []) if r[1] == 3]
        self.last3 = done3[-1] if done3 else None

    def can_start(self, j, now, sim):
        if j < 2:
            return True
        if len(sim.queues[0]) >= JOIN:
            return True
        if self.last3 is None:
            return False
        if CFG.get('no_linger'):
            return now - self.last3 <= 1e-9
        return now - self.last3 < LINGER - 1e-9

    def on_start(self, j, now):
        pass

    def on_complete(self, j, now):
        if j == 2:
            self.last3 = now
        return None

    def wakes(self, now, sim):
        return []


class Problem:
    N = 3
    STATIONS = ('queue',)
    STATION_OF = (0, 0, 0)
    NEXT = {0: None}
    Ctx = Ctx

    @staticmethod
    def eligible(j, job):
        return True

    @staticmethod
    def rank(s, job, now):
        return (job['q'], job['id'])

    @staticmethod
    def draw_service(j, job, p, rng):
        mu, sg = _ln(p, j)
        return float(rng.lognormal(mu, sg))

    @staticmethod
    def residual(j, job, e, p, rng):
        mu, sg = _ln(p, j)
        if e <= 0:
            return float(rng.lognormal(mu, sg))
        lo = ndtr((math.log(e) - mu) / sg)
        u = min(lo + (1 - lo) * rng.random(), 1 - 1e-15)
        return max(math.exp(mu + sg * float(ndtri(u))) - e, 0.0)

    @staticmethod
    def gen_arrivals(period, t0, t1, p, rng, next_id):
        out, t, rate = [], t0, (p['rate_flat'] if CFG.get('rates') == 'flat' else p['rates'][period])
        while rate > 0:
            t += rng.exponential(1.0 / rate)
            if t >= t1:
                break
            next_id += 1
            out.append({'t': t, 'id': next_id})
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
