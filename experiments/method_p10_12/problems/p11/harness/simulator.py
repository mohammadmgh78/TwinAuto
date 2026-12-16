"""P11 true simulator (written by us, not by an agent): clinic with a triage nurse (server 1) and two doctors (2, 3).

With an empty config.json it is the true system:
  - patients arrive in VISITS: a Poisson process of visits with a rate per half-hour period; a visit is one patient
    (probability 0.6) or two (0.4), the second arriving uniformly within 1 minute after the first;
  - each patient is urgent (U) with probability 0.3, else routine (R);
  - triage: one nurse, first come first served, lognormal service (mean 3, CV 0.4);
  - after triage the patient joins the doctor queue; doctors take the most urgent patient first and, within the same
    urgency, the one who has waited longest in the doctor queue. AGING: a routine patient who has waited more than 30
    minutes in the doctor queue counts as urgent (ranked with the urgent patients by the time they joined the queue);
  - after every event, free servers are offered patients in the order nurse, doctor 2, doctor 3;
  - consultation lognormal by urgency (U mean 14, R mean 9, CV 0.5).
Config keys (the planted errors, both true in the documents):
  single_arrivals  patients arrive one by one by a Poisson process (fit.py: rate per period from the patient counts)
  strict_priority  no aging: urgent always before routine
Input-model switches (2026-12-09, for the staged procedure; default = truth):
  arrival_process  'visits' (truth) or 'single' (= single_arrivals)
  doctor_group     'urgency' (truth) or 'pooled' (one consultation law for both urgencies)
Outputs per period: y1 mean doctor-queue wait of the patients who start with a doctor; y2 the same for routine
patients only; y3 share of doctor starts that waited more than 30 minutes; y4 time-average number waiting for a doctor.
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
AGE, LONG = 30.0, 30.0


def _ln(p, j, job):
    if j == 1:
        return p['nurse']
    return p['doctor_pooled'] if CFG.get('doctor_group') == 'pooled' else p['doctor'][job['cls']]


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
        return True

    def on_start(self, j, now):
        pass

    def on_complete(self, j, now):
        return None

    def wakes(self, now, sim):
        return []


class Problem:
    N = 3
    STATIONS = ('triage_queue', 'doctor_queue')
    STATION_OF = (0, 1, 1)
    NEXT = {0: 1, 1: None}
    Ctx = Ctx

    @staticmethod
    def eligible(j, job):
        return True

    @staticmethod
    def rank(s, job, now):
        if s == 0:
            return (job['q'], job['id'])
        urgent = job['cls'] == 'U' or (not CFG.get('strict_priority') and now - job['q'] > AGE + 1e-9)
        return (0 if urgent else 1, job['q'], job['id'])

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
        times = []
        if CFG.get('single_arrivals') or CFG.get('arrival_process') == 'single':
            t, rate = t0, p['rates'][period]
            while rate > 0:
                t += rng.exponential(1.0 / rate)
                if t >= t1:
                    break
                times.append(t)
        else:
            t, rate = t0, p['visit_rates'][period]
            while rate > 0:
                t += rng.exponential(1.0 / rate)
                if t >= t1:
                    break
                times.append(t)
                if rng.random() < p['p_pair']:
                    t2 = t + rng.uniform(0, p['pair_gap'])
                    if t2 < t1:
                        times.append(t2)
            times.sort()
        out = []
        for t in times:
            next_id += 1
            out.append({'t': t, 'id': next_id, 'cls': 'U' if rng.random() < p['p_urgent'] else 'R'})
        return out

    @staticmethod
    def outputs(sim):
        doc = [s for s in sim.starts if s[1] > 1]
        nan = float('nan')
        u = [s[3] for s in doc if s[2]['cls'] == 'U']
        r = [s[3] for s in doc if s[2]['cls'] == 'R']
        a = [s[3] for s in doc]
        return (float(np.mean(a)) if a else nan, float(np.mean(r)) if r else nan,
                float(np.mean([s[3] > LONG for s in doc])) if doc else nan, sim.area[1] / (sim.t_stop - sim.t_start))


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=30.0, record=False):
    return netsim.simulate(Problem, state, period, fixed, rng, params or _PARAMS, t_start, t_stop, record)
