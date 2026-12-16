"""The record of the day so far that every recorded state carries under 'today' (raw events, no summaries).

  clock        day, period, minutes since the day began
  arrivals     [time]
  starts       [time, agent, wait]
  completions  [time, agent, service time]
  agents       for each agent: busy (True/False) and the time of its last completion (None if none today)
Times are in minutes relative to the start of the current period (negative before it); lists are oldest first.
"""
L = 30.0
LISTS = ('arrivals', 'starts', 'completions')


def new(day):
    return {'clock': {'day': day, 'period': 0, 'minutes': 0.0}, 'arrivals': [], 'starts': [], 'completions': [],
            'agents': [{'busy': False, 'last_completion': None} for _ in range(3)]}


def copy_today(d):
    return {'clock': dict(d['clock']), **{k: list(d[k]) for k in LISTS}, 'agents': [dict(a) for a in d['agents']]}


def copy_state(st):
    """A copy the simulator may change freely (the records inside the lists are shared)."""
    out = {'queue': [dict(c) for c in st['queue']], 'servers': [None if s is None else dict(s) for s in st['servers']]}
    if 'today' in st:
        out['today'] = copy_today(st['today'])
    if 'ids' in st:
        out['ids'] = {k: list(v) for k, v in st['ids'].items()}
    return out


def arrive(d, t):
    d['arrivals'].append([round(t, 6)])


def start(d, t, agent, wait):
    d['starts'].append([round(t, 6), agent, round(max(wait, 0.0), 6)])
    d['agents'][agent - 1]['busy'] = True


def complete(d, t, agent, service):
    d['completions'].append([round(t, 6), agent, round(service, 6)])
    d['agents'][agent - 1] = {'busy': False, 'last_completion': round(t, 6)}


def advance(today, state, events):
    """The record at the start of the next period. events: (time, kind, id, agent 1-3) from the period start;
    state: the state at the period start, customers with the default ids (-1.. in the queue, -100.. with agents)."""
    d = copy_today(today)
    arr = {-(i + 1): c['arr'] for i, c in enumerate(state['queue'])}
    began = {-(100 + j): -s['elapsed'] for j, s in enumerate(state['servers']) if s is not None}
    for t, kind, cid, agent in events:
        if kind == 'arrive':
            arr[cid] = t
            arrive(d, t)
        elif kind == 'start':
            began[cid] = t
            start(d, t, agent, t - arr[cid])
        else:
            complete(d, t, agent, t - began[cid])
    for k in LISTS:
        d[k] = [[round(r[0] - L, 6)] + r[1:] for r in d[k]]
    for a in d['agents']:
        if a['last_completion'] is not None:
            a['last_completion'] = round(a['last_completion'] - L, 6)
    p = d['clock']['period'] + 1
    d['clock'] = {'day': d['clock']['day'], 'period': p, 'minutes': p * L}
    return d


KINDS = ('A', 'S1', 'S2', 'S3', 'C1', 'C2', 'C3')
WHAT = {'A': 'arrival', 'S': 'start by agent ', 'C': 'completion by agent '}


def name(k, n=1):
    if k == 'A':
        return 'arrivals' if n > 1 else 'arrival'
    return ('starts' if k[0] == 'S' else 'completions') + f' by agent {k[1]}' if n > 1 else WHAT[k[0]] + k[1]


def sequence(d):
    """All events of the day so far in order, as (time, kind). At one instant, starts come last."""
    s = [(r[0], 0, 'A') for r in d['arrivals']] + [(r[0], 0, f'C{r[1]}') for r in d['completions']] + \
        [(r[0], 1, f'S{r[1]}') for r in d['starts']]
    return [(t, k) for t, _, k in sorted(s)]


FEATURES = {**{f't_{k}': f'time since the last {name(k)} (min)' for k in KINDS},
            **{f'c_{a}_{b}': f'{name(a, 2)} since the last {name(b)}' for a in KINDS for b in KINDS if a != b}}


def features(seq, t):
    """Generic history quantities: 7 times and 42 counts. Counts start at the beginning of the day if there is none."""
    last = {k: None for k in KINDS}
    for i, (_, k) in enumerate(seq):
        last[k] = i
    out = {f't_{k}': None if last[k] is None else t - seq[last[k]][0] for k in KINDS}
    for b in KINDS:
        n = dict.fromkeys(KINDS, 0)
        for _, k in seq[0 if last[b] is None else last[b] + 1:]:
            n[k] += 1
        for a in KINDS:
            if a != b:
                out[f'c_{a}_{b}'] = n[a]
    return out
