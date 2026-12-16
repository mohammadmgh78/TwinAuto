"""Event-driven core of the P1-P5 true simulators (written by us, never shown to an agent).

A problem module supplies a `Problem` object with:
  N, STATIONS (state keys of the queues, in routing order), STATION_OF (station index of each server, 0-based),
  NEXT (station index -> next station index or None), PERIOD_LEN, OUT (number of outputs),
  eligible(j, job), rank(s, job, now) [or rank(s, job, now, ctx) when RANK_CTX is True], Ctx (availability rules; see
  below), draw_service(j, job, p, rng), residual(j, job, elapsed, p, rng), gen_arrivals(period, t0, t1, p, rng,
  next_id), outputs(sim); and, when ABANDON is True, draw_patience(job, waited, p, rng) -> patience measured from the
  arrival, larger than `waited`.
Ctx(state, t_start, prob) has: can_start(j, now, sim), on_start(j, now), on_complete(j, now) -> wake time or None,
wakes(now, sim) -> list of times, and optionally on_abandon(job, now).

State: {'next_id', <station keys>: [job, ...], 'servers': [None | job + {'elapsed', 'total'}], 'today'}.
job = {'id', 'arr' (arrival to the system), 'q' (time it joined its current queue), attributes}.
Times are minutes from the period start. Events: (time, kind, job id, server 1..N or None); kinds 'arrive', 'start',
'depart' and, with abandonment, 'abandon' (a job leaves the first queue when its patience runs out).
Order at one instant: completions (server 1..N), abandonments, arrivals, then timed rule changes; after every event
the free servers are offered jobs in server order until nothing more starts.

Patience (fixed input 'patience'): a dict {job id: patience} for the jobs that abandon in the period; a job not in the
dict does not abandon in the period. None: patience is drawn, conditionally on the wait so far for jobs already
waiting.
"""
import heapq
import itertools

TOL = 1e-9
DEP, ABN, ARR, WAKE = 0, 1, 2, 3


class Sim:
    def __init__(self, prob, state, period, fixed, rng, p, t_start, t_stop):
        self.prob, self.p, self.rng, self.period = prob, p, rng, period
        self.t_start, self.t_stop = t_start, t_stop
        self.abandon = getattr(prob, 'ABANDON', False)
        self.queues = [[dict(c) for c in state.get(k) or []] for k in prob.STATIONS]
        self.servers = [None] * prob.N
        self.heap, self.seq = [], itertools.count()
        self.events, self.starts, self.done, self.abandoned = [], [], [], []
        self.balked = []
        self.area = [0.0] * len(prob.STATIONS)
        self.t_prev = t_start
        svc = (fixed or {}).get('service')
        self.svc = {str(j): list((svc or {}).get(str(j)) or []) for j in range(1, prob.N + 1)} if svc is not None else None
        self.si = {str(j): 0 for j in range(1, prob.N + 1)}
        self.used = {str(j): [] for j in range(1, prob.N + 1)}
        fpat = (fixed or {}).get('patience') if self.abandon else None
        self.fpat = None if fpat is None else {str(k): v for k, v in fpat.items()}
        self.pat_used = {}
        for j, s in enumerate(state['servers']):
            if s is None:
                continue
            job = {k: v for k, v in s.items() if k not in ('elapsed', 'total')}
            el = s['elapsed']
            total = s['total'] if s.get('total') is not None else el + prob.residual(j + 1, job, el, p, rng)
            self.servers[j] = {'job': job, 'start': t_start - el, 'total': total}
            self.push(t_start + max(total - el, 0.0), DEP, ('depart', j))
        fa = (fixed or {}).get('arrivals')
        if fa is not None:
            arr = [dict(a) for a in fa if a['t'] >= t_start - TOL]
        else:
            arr = prob.gen_arrivals(period, t_start, t_stop, p, rng, state.get('next_id', 0))
        self.arrivals_used = [a for a in arr if a['t'] < t_stop]
        self.next_id = max([state.get('next_id', 0)] + [a['id'] for a in arr])
        if self.abandon:
            for c in self.queues[0]:
                self.schedule_abandon(c, t_start)
        for a in arr:
            self.push(a['t'], ARR, ('arrive', a))
        self.ctx = prob.Ctx(state, t_start, prob)
        self.push(t_start, WAKE, ('wake', None))

    def push(self, t, prio, item):
        heapq.heappush(self.heap, (t, prio, next(self.seq), item))

    def schedule_abandon(self, job, now):
        if self.fpat is not None:
            v = self.fpat.get(str(job['id']))
            if v is None:
                return
            t_ab = job['arr'] + float(v)
        else:
            t_ab = job['arr'] + float(self.prob.draw_patience(job, max(now - job['arr'], 0.0), self.p, self.rng))
        self.push(max(t_ab, now), ABN, ('abandon', job['id']))

    def draw(self, j, job):
        k = str(j + 1)
        if self.svc is not None and self.si[k] < len(self.svc[k]):
            self.si[k] += 1
            s = float(self.svc[k][self.si[k] - 1])
        else:
            s = float(self.prob.draw_service(j + 1, job, self.p, self.rng))
        self.used[k].append(s)
        return s

    def start(self, j, job, now):
        s = self.draw(j, job)
        self.servers[j] = {'job': job, 'start': now, 'total': s}
        self.starts.append((now, j + 1, job, now - job['q']))
        self.events.append((now, 'start', job['id'], j + 1))
        self.ctx.on_start(j, now)
        self.push(now + s, DEP, ('depart', j))

    def dispatch(self, now):
        prob = self.prob
        ctx_rank = getattr(prob, 'RANK_CTX', False)
        changed = True
        while changed:
            changed = False
            for j in range(prob.N):
                if self.servers[j] is not None or not self.ctx.can_start(j, now, self):
                    continue
                st = prob.STATION_OF[j]
                q = self.queues[st]
                el = [c for c in q if prob.eligible(j + 1, c)]
                if not el:
                    continue
                if ctx_rank:
                    best = min(el, key=lambda c: prob.rank(st, c, now, self.ctx))
                else:
                    best = min(el, key=lambda c: prob.rank(st, c, now))
                q.remove(best)
                self.start(j, best, now)
                changed = True
        for w in self.ctx.wakes(now, self):
            if w > now + TOL:
                self.push(w, WAKE, ('wake', None))

    def run(self):
        while self.heap and self.heap[0][0] < self.t_stop:
            now, prio, _, (kind, x) = heapq.heappop(self.heap)
            for i, q in enumerate(self.queues):
                self.area[i] += len(q) * (now - self.t_prev)
            self.t_prev = now
            if kind == 'arrive':
                job = {k: v for k, v in x.items() if k != 't'}
                job.update(arr=now, q=now)
                bk = getattr(self.prob, 'balks', None)
                if bk is not None and bk(job, len(self.queues[0]), now):
                    self.events.append((now, 'balk', job['id'], None))      # leaves at once: the queue is too long
                    self.balked.append((now, job))
                    if hasattr(self.ctx, 'on_abandon'):
                        self.ctx.on_abandon(job, now)
                else:
                    self.queues[0].append(job)
                    self.events.append((now, 'arrive', job['id'], None))
                    if self.abandon:
                        self.schedule_abandon(job, now)
            elif kind == 'abandon':
                q = self.queues[0]
                job = next((c for c in q if c['id'] == x), None)
                if job is None:
                    continue                                    # it has started service
                q.remove(job)
                self.events.append((now, 'abandon', job['id'], None))
                self.abandoned.append((now, job, now - job['arr']))
                self.pat_used[job['id']] = now - job['arr']
                if hasattr(self.ctx, 'on_abandon'):
                    self.ctx.on_abandon(job, now)
            elif kind == 'depart':
                s = self.servers[x]
                self.servers[x] = None
                job = s['job']
                self.events.append((now, 'depart', job['id'], x + 1))
                self.done.append((now, x + 1, job, now - s['start']))
                w = self.ctx.on_complete(x, now)
                if w is not None:
                    self.push(w, WAKE, ('wake', None))
                nxt = self.prob.NEXT[self.prob.STATION_OF[x]]
                if nxt is not None:
                    job = dict(job, q=now)
                    self.queues[nxt].append(job)
            self.dispatch(now)
        for i, q in enumerate(self.queues):
            self.area[i] += len(q) * (self.t_stop - self.t_prev)

    def end_state(self):
        out = {'next_id': self.next_id}
        for k, q in zip(self.prob.STATIONS, self.queues):
            out[k] = [dict(c) for c in q]
        out['servers'] = [None if s is None else {**s['job'], 'elapsed': self.t_stop - s['start'], 'total': s['total']}
                          for s in self.servers]
        return out


def simulate(prob, state, period, fixed, rng, p, t_start=0.0, t_stop=30.0, record=False):
    sim = Sim(prob, state, period, fixed, rng, p, t_start, t_stop)
    sim.run()
    out = {'y': prob.outputs(sim)}
    if record:
        out['events'] = sim.events
        out['state'] = sim.end_state()
        out['inputs'] = {'arrivals': sim.arrivals_used, 'service': sim.used}
        if sim.abandon:
            out['inputs']['patience'] = {str(k): v for k, v in sim.pat_used.items()}
    return out


# ---------------------------------------------------------------- the day so far (shared by every problem)

def server_history(today, j):
    """[(start, completion or None)] of server j (1-based) today, in order."""
    st = sorted((r[0], r[2]) for r in today['starts'] if r[1] == j)
    done = {r[2]: r[0] for r in today['completions'] if r[1] == j}
    return [(s, done.get(i)) for s, i in st]
