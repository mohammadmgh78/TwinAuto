"""Step replay on the P01 help desk: a worked example with generated traces.

Real system : 2 servers, one FIFO queue, capacity 8 in system (balk at 8),
              Server 1 takes the head whenever free,
              Server 2 takes the head only if at least 3 are waiting
              (checked when Server 2 becomes free and when a customer joins).
Model       : identical, except Server 2's threshold is 5 (the P01 builder's fault).

The script
  1. generates arrival times and service times (one per customer),
  2. runs the real system and records its event log and the full state before every event,
  3. step replay: for every real event k, hot-starts the model in the real state just
     before event k, runs it until the next real event k+1, and compares the step,
  4. runs the model freely from time 0 on the same traces (no re-sync), for contrast,
  5. prints Markdown tables.

Run:  python -I extension/token_replay_example.py [--seed 15] [--horizon 10]
"""
import argparse
import copy
import heapq
import itertools
import sys

import numpy as np

CAPACITY = 8
REAL_THRESHOLD = 3
MODEL_THRESHOLD = 5
MU, SIGMA = 0.316, 0.555          # lognormal service, mean 1.6 min, CV 0.6
RATE = 1.15                        # arrivals per minute (P01 peak period)


def sub(k):
    return 'C' + str(k).translate(str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉'))


def make_traces(seed, horizon, n_initial):
    rng = np.random.default_rng(seed)
    times, t = [], 0.0
    while True:
        t += rng.exponential(1.0 / RATE)
        if t >= horizon:
            break
        times.append(round(t, 2))
    arrivals = [(a, n_initial + i + 1) for i, a in enumerate(times)]
    service = [round(float(s), 2) for s in rng.lognormal(MU, SIGMA, size=n_initial + len(times))]
    return arrivals, service


class Sim:
    """Event-driven run of the help desk from a full state.

    state = {'time': t, 'queue': [cid, ...] front first,
             'servers': [(cid, completion_time) or None, (cid, completion_time) or None]}
    arrivals = [(time, cid)], service[cid - 1] = service time of customer cid.
    """

    def __init__(self, state, arrivals, service, threshold):
        self.queue = list(state['queue'])
        self.servers = list(state['servers'])
        self.service, self.threshold = service, threshold
        self.heap, self.seq = [], itertools.count()
        for j, srv in enumerate(self.servers):
            if srv is not None:
                heapq.heappush(self.heap, (srv[1], 0, next(self.seq), ('finish', j)))
        for a, cid in arrivals:
            if a >= state['time']:
                heapq.heappush(self.heap, (a, 1, next(self.seq), ('arrive', cid)))

    def state(self, t):
        return {'time': t, 'queue': list(self.queue), 'servers': list(self.servers)}

    def peek(self):
        if not self.heap:
            return None
        t, _, _, (kind, x) = self.heap[0]
        return describe(t, kind, x, self.servers)

    def _start(self, j, now):
        cid = self.queue.pop(0)
        self.servers[j] = (cid, round(now + self.service[cid - 1], 2))
        heapq.heappush(self.heap, (self.servers[j][1], 0, next(self.seq), ('finish', j)))
        return cid

    def _s1(self, now, out):
        if self.servers[0] is None:
            if self.queue:
                out.append(('L3', f'S1 starts {sub(self._start(0, now))}'))
            else:
                out.append(('L3', 'S1 stays idle'))

    def _s2(self, now, out):
        if self.servers[1] is None:
            if len(self.queue) >= self.threshold:
                out.append(('L4', f'S2 starts {sub(self._start(1, now))}'))
            else:
                out.append(('L4', 'S2 stays idle'))

    def step(self):
        """Process the next event. Returns (time, event text, [(component, decision)])."""
        now, _, _, (kind, x) = heapq.heappop(self.heap)
        decisions = []
        if kind == 'arrive':
            if len(self.queue) + sum(s is not None for s in self.servers) >= CAPACITY:
                return now, f'{sub(x)} arrives', [('L1', 'balk')]
            decisions.append(('L1', 'admit'))
            self.queue.append(x)
            self._s1(now, decisions)
            self._s2(now, decisions)
            return now, f'{sub(x)} arrives', decisions
        j = x
        text = f'S{j + 1} finishes {sub(self.servers[j][0])}'
        self.servers[j] = None
        (self._s1 if j == 0 else self._s2)(now, decisions)
        return now, text, decisions


def describe(t, kind, x, servers):
    if kind == 'arrive':
        return f'{t:.2f} {sub(x)} arrives'
    return f'{t:.2f} S{x + 1} finishes {sub(servers[x][0])}'


def run(start, arrivals, service, threshold, horizon):
    """Full run. Returns a list of steps: (time, event, decisions, state before the event)."""
    sim = Sim(start, arrivals, service, threshold)
    steps = []
    while sim.heap and sim.heap[0][0] <= horizon:
        before = sim.state(sim.heap[0][0])
        t, ev, dec = sim.step()
        steps.append((t, ev, dec, before))
    return steps, sim.state(horizon)


def replay_step(real_steps, k, arrivals, service, threshold, horizon):
    """Hot-start the model in the real state before event k and run it until real event k+1."""
    t_k, _, _, s_k = real_steps[k]
    t_next = real_steps[k + 1][0] if k + 1 < len(real_steps) else horizon
    sim = Sim(s_k, arrivals, service, threshold)
    t, ev, dec = sim.step()                       # event k itself, with the model's decisions
    extra = []
    while sim.heap and sim.heap[0][0] < t_next:   # anything the model does before event k+1
        extra.append(sim.step())
    return dec, extra, sim.peek(), sim.state(t_next)


def fmt_queue(q):
    return ' '.join(sub(c) for c in q) or '—'


def fmt_srv(s):
    return f'{sub(s[0])} (till {s[1]:.2f})' if s else 'idle'


def fmt_dec(dec):
    return '; '.join(d for _, d in dec) or '—'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, default=15)
    ap.add_argument('--horizon', type=float, default=10.0)
    args = ap.parse_args()

    # start state: C1 in Server 1 (1.10 min left), C2 in Server 2 (0.80 min left), C3 C4 waiting
    arrivals, service = make_traces(args.seed, args.horizon, n_initial=4)
    service[0], service[1] = 1.10, 0.80
    start = {'time': 0.0, 'queue': [3, 4], 'servers': [(1, 1.10), (2, 0.80)]}

    print(f'## Traces (seed {args.seed}, horizon {args.horizon} min)\n')
    print('| Customer | Arrival time | Service time |\n|---|---|---|')
    arr = {cid: a for a, cid in arrivals}
    for cid in range(1, len(service) + 1):
        a = arr.get(cid)
        a_txt = 'in system at 0' if cid <= 4 else f'{a:.2f}'
        note = ' (remaining)' if cid <= 2 else ''
        print(f'| {sub(cid)} | {a_txt} | {service[cid - 1]:.2f}{note} |')

    real_steps, _ = run(start, arrivals, service, REAL_THRESHOLD, args.horizon)

    print('\n## Real log: events, decisions, and the state before each event\n')
    print('| # | Time | Event | Queue before | S1 before | S2 before | Real decisions |')
    print('|---|---|---|---|---|---|---|')
    for k, (t, ev, dec, s) in enumerate(real_steps, 1):
        print(f'| {k} | {t:.2f} | {ev} | {fmt_queue(s["queue"])} | {fmt_srv(s["servers"][0])} '
              f'| {fmt_srv(s["servers"][1])} | {fmt_dec(dec)} |')

    print('\n## Step replay: model hot-started before each real event, run to the next real event\n')
    print('| # | Time | Event | Real decisions | Model decisions | Extra model events | '
          'Next event same? | State at next event same? | Result |')
    print('|---|---|---|---|---|---|---|---|---|')
    tally = {}
    by_w = {}
    for k, (t, ev, dec_real, s) in enumerate(real_steps):
        dec_model, extra, nxt, s_model_next = replay_step(real_steps, k, arrivals, service,
                                                          MODEL_THRESHOLD, args.horizon)
        if k + 1 < len(real_steps):
            t1, ev1, _, s_real_next = real_steps[k + 1]
            real_next = f'{t1:.2f} {ev1}'
        else:
            real_next, s_real_next = None, None
        same_dec = dec_real == dec_model
        same_next = real_next is None or nxt == real_next
        same_state = s_real_next is None or (
            s_model_next['queue'] == s_real_next['queue'] and s_model_next['servers'] == s_real_next['servers'])
        comps_real = {c for c, _ in dec_real}
        for c in comps_real:
            tally.setdefault(c, [0, 0])
            tally[c][0] += 1
        if not same_dec:
            blamed = sorted({c for (c, d) in dec_real if (c, d) not in dec_model} |
                            {c for (c, d) in dec_model if (c, d) not in dec_real})
            for c in blamed:
                tally.setdefault(c, [0, 0])
                tally[c][1] += 1
            result = f'**mismatch: decision, blame {", ".join(blamed)}**'
        elif extra or not same_next:
            result = '**mismatch: timing / scheduling**'
        elif not same_state:
            result = '**mismatch: state update**'
        else:
            result = 'match'
        for c, d in dec_real:
            if c == 'L4':
                w = len(s['queue']) + (1 if ev.endswith('arrives') and ('L1', 'admit') in dec_real else 0)
                if ev.endswith('arrives') and ('L3', 'S1 starts') in [(cc, dd[:9]) for cc, dd in dec_real]:
                    w -= 1
                r = by_w.setdefault(w, [0, 0, 0, 0])
                dm = dict(dec_model).get('L4', '')
                r[0] += 1
                r[1] += d.startswith('S2 starts')
                r[2] += dm.startswith('S2 starts')
                r[3] += d != dm
        mark = (lambda x: x) if same_dec else (lambda x: f'**{x}**')
        print(f'| {k + 1} | {t:.2f} | {ev} | {mark(fmt_dec(dec_real))} | {mark(fmt_dec(dec_model))} '
              f'| {"; ".join(e for _, e, _ in extra) or "none"} | {"yes" if same_next else "no"} '
              f'| {"yes" if same_state else "no"} | {result} |')

    print('\n## Summary per component\n')
    print('| Component | Decisions | Mismatches |\n|---|---|---|')
    for c in sorted(tally):
        print(f'| {c} | {tally[c][0]} | {tally[c][1]} |')
    print('\n### Server 2 (L4) decisions by number waiting W\n')
    print('| W | Decisions | Real starts | Model starts | Mismatches |\n|---|---|---|---|---|')
    for w in sorted(by_w):
        print(f'| {w} | ' + ' | '.join(map(str, by_w[w])) + ' |')

    model_steps, _ = run(start, arrivals, service, MODEL_THRESHOLD, args.horizon)
    print('\n## Contrast: the model run freely from time 0 (no hot starts)\n')
    print('| # | Real event | Model event |\n|---|---|---|')
    for i in range(max(len(real_steps), len(model_steps))):
        r = f'{real_steps[i][0]:.2f} {real_steps[i][1]} ({fmt_dec(real_steps[i][2])})' if i < len(real_steps) else '—'
        m = f'{model_steps[i][0]:.2f} {model_steps[i][1]} ({fmt_dec(model_steps[i][2])})' if i < len(model_steps) else '—'
        print(f'| {i + 1} | {r} | {m} |')


if __name__ == '__main__':
    main()
