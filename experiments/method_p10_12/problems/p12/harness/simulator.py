"""P12 true simulator (written by us, not by an agent): warehouse with two pickers (servers 1, 2) and a packer (3).

With an empty config.json it is the true system:
  - orders arrive by a Poisson process with a rate per half-hour period; order size (items) is 1 + Poisson(3);
  - one order queue, first come first served; a picker that finishes puts the order into the pack queue (first come
    first served) for the packer;
  - a picker does not start an order while 4 or more orders wait in the pack queue (not counting the one being packed);
  - BATCHING: a free picker starts the next order only when 3 or more orders are waiting to be picked, or when the
    order that has waited longest has waited 6 minutes or more;
  - after every event, free servers are offered orders in the order picker 1, picker 2, packer, repeated until nothing
    more starts;
  - pick time lognormal with mean 1 + 0.9 x size and CV 0.3; pack time lognormal, mean 2.5, CV 0.4.
Config keys (the planted errors, both true in the documents):
  no_batching   a free picker starts an order at once
  pooled_pick   one lognormal for all pick times, whatever the size
Input-model switches (2026-12-09, for the staged procedure; default = truth):
  pick_group    'size' (truth) or 'pooled' (= pooled_pick)
  pack_family   'lognormal' (truth) or 'exp' (exponential pack time with the fitted mean)
  rates         'period' (truth) or 'flat' (one rate for the whole day)
Outputs per period: y1 mean wait (arrival to pick start) of the orders that start picking; y2 mean time from arrival
to the end of packing of the orders packed in the period; y3 share of the pick starts that waited more than 10
minutes; y4 time-average number of orders waiting to be picked.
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
BATCH, TIMEOUT, PACK_LIMIT, LONG = 3, 6.0, 4, 10.0


def _ln(p, j, job):
    if j == 3:
        return p['pack']
    if CFG.get('pooled_pick') or CFG.get('pick_group') == 'pooled':
        return p['pick_pooled']
    a, b, sg = p['pick_a'], p['pick_b'], p['pick_sigma']
    return math.log(a + b * job['size']) - sg * sg / 2, sg


def _residual_ln(mu, sg, e, rng):
    if e <= 0:
        return float(rng.lognormal(mu, sg))
    lo = ndtr((math.log(e) - mu) / sg)
    u = min(lo + (1 - lo) * rng.random(), 1 - 1e-15)
    return max(math.exp(mu + sg * float(ndtri(u))) - e, 0.0)


class Ctx:
    def __init__(self, state, t_start, prob):
        pass

    def can_start(self, j, now, sim):
        if j == 2:
            return True
        if len(sim.queues[1]) >= PACK_LIMIT:
            return False
        if CFG.get('no_batching'):
            return True
        q = sim.queues[0]
        return len(q) >= BATCH or (bool(q) and now - min(c['q'] for c in q) >= TIMEOUT - 1e-6)

    def on_start(self, j, now):
        pass

    def on_complete(self, j, now):
        return None

    def wakes(self, now, sim):
        q = sim.queues[0]
        if CFG.get('no_batching') or not q:
            return []
        return [min(c['q'] for c in q) + TIMEOUT]


class Problem:
    N = 3
    STATIONS = ('queue', 'pack_queue')
    STATION_OF = (0, 0, 1)
    NEXT = {0: 1, 1: None}
    Ctx = Ctx

    @staticmethod
    def eligible(j, job):
        return True

    @staticmethod
    def rank(s, job, now):
        return (job['q'], job['id'])

    @staticmethod
    def draw_service(j, job, p, rng):
        if j == 3 and CFG.get('pack_family') == 'exp':
            return float(rng.exponential(p['pack_exp']))
        mu, sg = _ln(p, j, job)
        return float(rng.lognormal(mu, sg))

    @staticmethod
    def residual(j, job, e, p, rng):
        if j == 3 and CFG.get('pack_family') == 'exp':
            return float(rng.exponential(p['pack_exp']))          # memoryless
        mu, sg = _ln(p, j, job)
        return _residual_ln(mu, sg, e, rng)

    @staticmethod
    def gen_arrivals(period, t0, t1, p, rng, next_id):
        out, t, rate = [], t0, (p['rate_flat'] if CFG.get('rates') == 'flat' else p['rates'][period])
        while rate > 0:
            t += rng.exponential(1.0 / rate)
            if t >= t1:
                break
            next_id += 1
            out.append({'t': t, 'id': next_id, 'size': 1 + int(rng.poisson(p['size_mean'] - 1))})
        return out

    @staticmethod
    def outputs(sim):
        pick = [s[3] for s in sim.starts if s[1] < 3]
        packed = [d[0] - d[2]['arr'] for d in sim.done if d[1] == 3]
        nan = float('nan')
        return (float(np.mean(pick)) if pick else nan, float(np.mean(packed)) if packed else nan,
                float(np.mean([w > LONG for w in pick])) if pick else nan, sim.area[0] / (sim.t_stop - sim.t_start))


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=30.0, record=False):
    return netsim.simulate(Problem, state, period, fixed, rng, params or _PARAMS, t_start, t_stop, record)
