"""The documents' model with surrogate rules (('c1',)) wired in (reference wiring by the harness)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import netsim  # noqa: E402
import simulator_base as B  # noqa: E402
from surrogates import surrogate as sg  # noqa: E402

KINDS = ('c1',)
WAKE = getattr(netsim, 'WAKE', 2)
ATTR = sg.CFG['attr']
_params = B._PARAMS


class SSim(netsim.Sim):
    def __init__(self, prob, state, period, fixed, rng, p, t_start, t_stop):
        self.today = state.get('today') or {}
        self.attr = {}
        for k in prob.STATIONS:
            for c in state.get(k) or []:
                self.attr[c['id']] = c.get(ATTR) if ATTR else None
        for s in state['servers']:
            if s is not None:
                self.attr[s['id']] = s.get(ATTR) if ATTR else None
        for a in (fixed or {}).get('arrivals') or []:
            self.attr[a['id']] = a.get(ATTR) if ATTR else None
        super().__init__(prob, state, period, fixed, rng, p, t_start, t_stop)
        for a in self.arrivals_used:
            self.attr[a['id']] = a.get(ATTR) if ATTR else None

    def view(self):
        day = sg.Day(self.today)
        for e in self.events:
            t, kind, i, j = e[:4]
            if kind == 'arrive':
                day.arrive(t, i, self.attr.get(i))
            elif kind == 'abandon':
                day.abandon(t, i, self.attr.get(i))
        for t, j, job, wait in self.starts:
            day.start(t, j, job['id'], wait)
        for d in self.done:
            day.complete(d[0], d[1], d[2]['id'], d[3])
        queues = {k: q for k, q in zip(self.prob.STATIONS, self.queues)}
        servers = [None if s is None else {} for s in self.servers]
        return queues, servers, day

    def dispatch(self, now):
        prob = self.prob
        ctx_rank = getattr(prob, 'RANK_CTX', False)
        changed = True
        while changed:
            changed = False
            for j in range(prob.N):
                if self.servers[j] is not None:
                    continue
                st = prob.STATION_OF[j]
                q = self.queues[st]
                el = [c for c in q if prob.eligible(j + 1, c)]
                if not el:
                    continue
                if 'c1' in KINDS:
                    queues, servers, day = self.view()
                    if not sg.start_now(queues, servers, day, now, j + 1):
                        continue
                elif not self.ctx.can_start(j, now, self):
                    continue
                if 'c2' in KINDS and len({str(c.get(ATTR)) for c in el}) > 1:
                    queues, servers, day = self.view()
                    v = sg.which_class(queues, servers, day, now, j + 1)
                    el = [c for c in el if str(c.get(ATTR)) == v] or el
                if ctx_rank:
                    best = min(el, key=lambda c: prob.rank(st, c, now, self.ctx))
                else:
                    best = min(el, key=lambda c: prob.rank(st, c, now))
                q.remove(best)
                self.start(j, best, now)
                changed = True
        if 'c1' in KINDS:
            queues, servers, day = self.view()
            for j in range(prob.N):
                if self.servers[j] is None:
                    d = sg.next_start(queues, servers, day, now, j + 1)
                    if d is not None:
                        self.push(now + d, WAKE, ('wake', None))
        else:
            for w in self.ctx.wakes(now, self):
                if w > now + netsim.TOL:
                    self.push(w, WAKE, ('wake', None))


def simulate_period(state, period, fixed, rng, params=None, t_start=0.0, t_stop=30.0, record=False):
    sim = SSim(B.Problem, state, period, fixed, rng, params or _params, t_start, t_stop)
    sim.run()
    out = {'y': B.Problem.outputs(sim)}
    if record:
        out['events'] = sim.events
        out['state'] = sim.end_state()
        out['inputs'] = {'arrivals': sim.arrivals_used, 'service': sim.used}
        if getattr(sim, 'abandon', False):
            out['inputs']['patience'] = {str(a[1]['id']): a[2] for a in sim.abandoned}
    return out
