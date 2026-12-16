"""Discrete-event simulation of the clinic (one 30-minute period, or part of one).

Servers: index 0 = triage nurse (server 1), index 1 = Doctor 2 (server 2),
index 2 = Doctor 3 (server 3).
"""
import json
import math
import os

from scipy.stats import norm

TOL = 1e-6          # time tolerance in minutes
WAIT_LIMIT = 30.0   # minutes, for y3

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, 'params.json'), encoding='utf-8') as _f:
    _DEFAULT_PARAMS = json.load(_f)

# Event priority at equal times: consultation ends (server 2, then 3),
# triage ends, then arrivals.
_PRIO_DEPART_2 = 0
_PRIO_DEPART_3 = 1
_PRIO_TRIAGE_END = 2
_PRIO_ARRIVE = 3


def _lognormal_residual(rng, dist, elapsed):
    """Draw a lognormal service X conditional on X > elapsed (inverse-CDF method)."""
    mu, sigma = dist['mu'], dist['sigma']
    if elapsed <= 0:
        return float(rng.lognormal(mu, sigma))
    fe = float(norm.cdf((math.log(elapsed) - mu) / sigma))
    u = fe + float(rng.random()) * (1.0 - fe)
    u = min(max(u, fe), 1.0 - 1e-12)
    return float(math.exp(mu + sigma * norm.ppf(u)))


def _fixed_list(service, server):
    if service is None:
        return []
    lst = service.get(str(server))
    if lst is None:
        lst = service.get(server)
    return list(lst or [])


class _Clinic:
    def __init__(self, state, period, fixed, rng, params, t_start, t_stop, record):
        self.rng = rng
        self.params = params
        self.t_start = float(t_start)
        self.t_stop = float(t_stop)
        self.record = record
        self.period = period
        self.today = state.get('today') or {}

        self.triage_q = [self._copy_patient(p) for p in state['triage_queue']]
        self.doctor_q = [self._copy_patient(p) for p in state['doctor_queue']]
        self.next_id = int(state['next_id'])

        # Servers: None if free, else dict with patient fields, 'start' (time the
        # service began, so elapsed = now - start) and 'total' (service requirement).
        self.srv = [None, None, None]
        for k in range(3):
            s = state['servers'][k]
            if s is None:
                continue
            elapsed0 = float(s['elapsed'])
            if s.get('total') is not None:
                total = float(s['total'])
            else:
                total = _lognormal_residual(rng, self._dist(k + 1), elapsed0)
            p = self._copy_patient(s)
            p['start'] = self.t_start - elapsed0
            p['total'] = total
            p['end'] = max(self.t_start, p['start'] + total)
            self.srv[k] = p

        self.fixed_service = {k: _fixed_list(fixed.get('service'), k) for k in (1, 2, 3)}
        self.fixed_ptr = {1: 0, 2: 0, 3: 0}

        self.in_service_inputs = {'1': [], '2': [], '3': []}
        self.events = []
        self.arrivals_processed = []
        self.waits = []          # (wait, cls) for every doctor start in the window
        self.area = 0.0          # integral of doctor-queue length
        self.last_t = self.t_start
        self.max_id = self.next_id

    # ----- helpers -------------------------------------------------------
    @staticmethod
    def _copy_patient(p):
        return {'id': int(p['id']), 'arr': float(p['arr']), 'q': float(p['q']), 'cls': p['cls']}

    def _dist(self, server):
        return self.params['triage'] if server == 1 else self.params['consult']

    def _draw_service(self, server):
        """Service requirement for a patient that server starts now."""
        lst = self.fixed_service[server]
        ptr = self.fixed_ptr[server]
        if ptr < len(lst):
            value = float(lst[ptr])
            self.fixed_ptr[server] = ptr + 1
        else:
            d = self._dist(server)
            value = float(self.rng.lognormal(d['mu'], d['sigma']))
        self.in_service_inputs[str(server)].append(value)
        return value

    def _advance(self, t):
        if t > self.last_t:
            self.area += len(self.doctor_q) * (t - self.last_t)
            self.last_t = t

    @staticmethod
    def _pop_first(queue, key):
        idx = min(range(len(queue)), key=lambda i: key(queue[i]))
        return queue.pop(idx)

    # ----- dispatch rule -------------------------------------------------
    def _begin(self, k, p, now, total):
        patient = dict(p)
        patient['start'] = now
        patient['total'] = total
        patient['end'] = now + total
        self.srv[k] = patient

    def _dispatch(self, now):
        # Server 1 (triage nurse): first come, first served.
        if self.srv[0] is None and self.triage_q:
            p = self._pop_first(self.triage_q, lambda x: (x['q'], x['id']))
            total = self._draw_service(1)
            self._begin(0, p, now, total)
            if self.record:
                self.events.append((now, 'start', p['id'], 1))
        # Servers 2 and 3 (doctors): urgent first, then longest waiting.
        for k in (1, 2):
            if self.srv[k] is None and self.doctor_q:
                p = self._pop_first(self.doctor_q,
                                    lambda x: (0 if x['cls'] == 'U' else 1, x['q'], x['id']))
                wait = now - p['q']
                total = self._draw_service(k + 1)
                self._begin(k, p, now, total)
                self.waits.append((wait, p['cls']))
                if self.record:
                    self.events.append((now, 'start', p['id'], k + 1))

    # ----- arrivals ------------------------------------------------------
    def _make_arrivals(self, fixed):
        # Demand factor D of this day, drawn again in this call from its conditional
        # distribution given the arrivals already recorded today:
        # gamma with shape k + N and rate k + E.
        lam_period = float(self.params['arrival_rate'][self.period])
        k_demand = float(self.params['k'])
        n_before = len(self.today.get('arrivals') or [])
        e_before = sum(30.0 * float(self.params['arrival_rate'][q]) for q in range(self.period))
        e_before += lam_period * self.t_start
        demand = float(self.rng.gamma(k_demand + n_before, 1.0 / (k_demand + e_before)))

        # Period factor F of this period, drawn again in this call from its conditional
        # distribution given the arrivals already recorded in the current period:
        # gamma with shape j + N_p and rate j + D * lambda_period * t_start.
        j_period = float(self.params['j'])
        n_period = sum(1 for a in (self.today.get('arrivals') or [])
                       if 0.0 <= float(a[0]) < self.t_start)
        factor = float(self.rng.gamma(j_period + n_period,
                                      1.0 / (j_period + demand * lam_period * self.t_start)))

        given = fixed.get('arrivals')
        if given is not None:
            arr = [{'t': float(a['t']), 'id': int(a['id']), 'cls': a['cls']} for a in given]
            arr = [a for a in arr if self.t_start - TOL <= a['t'] < self.t_stop - TOL]
            arr.sort(key=lambda a: (a['t'], a['id']))
            return arr

        lam = demand * factor * lam_period
        times = []
        if lam > 0:
            t = self.t_start
            while True:
                t += float(self.rng.exponential(1.0 / lam))
                if t >= self.t_stop - TOL:
                    break
                times.append(t)
        p_urgent = float(self.params['p_urgent'])
        arr = []
        for i, t in enumerate(times):
            cls = 'U' if self.rng.random() < p_urgent else 'R'
            arr.append({'t': t, 'id': self.next_id + i + 1, 'cls': cls})
        return arr

    # ----- main loop -----------------------------------------------------
    def run(self, fixed):
        self.arrivals = self._make_arrivals(fixed)
        ptr = 0
        now = self.t_start
        self._dispatch(now)

        while True:
            cands = []
            for k, prio in ((1, _PRIO_DEPART_2), (2, _PRIO_DEPART_3)):
                if self.srv[k] is not None:
                    cands.append((self.srv[k]['end'], prio, 'depart', k))
            if self.srv[0] is not None:
                cands.append((self.srv[0]['end'], _PRIO_TRIAGE_END, 'triage_end', 0))
            if ptr < len(self.arrivals):
                cands.append((self.arrivals[ptr]['t'], _PRIO_ARRIVE, 'arrive', ptr))
            if not cands:
                break

            tmin = min(c[0] for c in cands)
            chosen = min((c for c in cands if c[0] <= tmin + TOL), key=lambda c: c[1])
            t = max(chosen[0], now)
            if t >= self.t_stop - TOL:
                break
            now = t

            kind = chosen[2]
            self._advance(now)
            if kind == 'depart':
                k = chosen[3]
                patient = self.srv[k]
                self.srv[k] = None
                if self.record:
                    self.events.append((now, 'depart', patient['id'], k + 1))
            elif kind == 'triage_end':
                patient = self.srv[0]
                # Step (b): the patient keeps id, arr, cls and joins the doctor queue with q = now.
                self.doctor_q.append({'id': patient['id'], 'arr': patient['arr'],
                                      'q': now, 'cls': patient['cls']})
                self.srv[0] = None
                if self.record:
                    self.events.append((now, 'depart', patient['id'], 1))
            else:  # arrive
                a = self.arrivals[chosen[3]]
                ptr += 1
                self.triage_q.append({'id': a['id'], 'arr': now, 'q': now, 'cls': a['cls']})
                self.max_id = max(self.max_id, a['id'])
                self.arrivals_processed.append({'t': now, 'id': a['id'], 'cls': a['cls']})
                if self.record:
                    self.events.append((now, 'arrive', a['id'], None))

            self._dispatch(now)

        self._advance(self.t_stop)

    # ----- outputs -------------------------------------------------------
    def outputs(self):
        waits = [w for w, _ in self.waits]
        nan = float('nan')
        y1 = sum(waits) / len(waits) if waits else nan
        r_waits = [w for w, c in self.waits if c == 'R']
        y2 = sum(r_waits) / len(r_waits) if r_waits else nan
        y3 = sum(1 for w in waits if w > WAIT_LIMIT) / len(waits) if waits else nan
        length = self.t_stop - self.t_start
        y4 = self.area / length if length > 0 else nan
        return (y1, y2, y3, y4)

    def state_out(self):
        servers = []
        for s in self.srv:
            if s is None:
                servers.append(None)
            else:
                servers.append({'id': s['id'], 'cls': s['cls'], 'arr': s['arr'], 'q': s['q'],
                                'elapsed': self.t_stop - s['start'], 'total': s['total']})
        return {
            'next_id': self.max_id,
            'triage_queue': [dict(p) for p in self.triage_q],
            'doctor_queue': [dict(p) for p in self.doctor_q],
            'servers': servers,
        }


def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    """Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True."""
    if params is None:
        params = _DEFAULT_PARAMS
    fixed = fixed or {}
    sim = _Clinic(state, period, fixed, rng, params, t_start, t_stop, record)
    sim.run(fixed)
    out = {'y': sim.outputs()}
    if record:
        out['events'] = sim.events
        out['state'] = sim.state_out()
        out['inputs'] = {
            'arrivals': sim.arrivals_processed,
            'service': {k: list(v) for k, v in sim.in_service_inputs.items()},
        }
    return out
