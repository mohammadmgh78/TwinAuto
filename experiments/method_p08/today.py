"""The record of the day so far that every recorded state carries under 'today' (raw events, no summaries).

  clock        day, period, minutes since the day began
  arrivals     [time, type]
  starts       [time, type, agent, wait]
  completions  [time, type, agent, service time]
  hangups      [time, type, wait]
  agents       for each agent: type of the last customer it took, and when it became free (None while busy)
Times are in minutes relative to the start of the current period (negative before it); lists are oldest first.
"""
L = 30.0
LISTS = ('arrivals', 'starts', 'completions', 'hangups')


def new(day):
    return {'clock': {'day': day, 'period': 0, 'minutes': 0.0}, 'arrivals': [], 'starts': [], 'completions': [], 'hangups': [],
            'agents': [{'last': None, 'free_since': 0.0} for _ in range(3)]}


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


def arrive(d, t, cls):
    d['arrivals'].append([round(t, 6), cls])


def start(d, t, cls, agent, wait):
    d['starts'].append([round(t, 6), cls, agent, round(max(wait, 0.0), 6)])
    d['agents'][agent - 1] = {'last': cls, 'free_since': None}


def complete(d, t, cls, agent, service):
    d['completions'].append([round(t, 6), cls, agent, round(service, 6)])
    d['agents'][agent - 1]['free_since'] = round(t, 6)


def hangup(d, t, cls, wait):
    d['hangups'].append([round(t, 6), cls, round(max(wait, 0.0), 6)])


def advance(today, state, events):
    """The record at the start of the next period. events: (time, kind, id, agent 1-3, type) from the period start;
    state: the state at the period start, customers with the default ids (-1.. in the queue, -100.. with agents)."""
    d = copy_today(today)
    arr = {-(i + 1): c['arr'] for i, c in enumerate(state['queue'])}
    began = {-(100 + j): -s['elapsed'] for j, s in enumerate(state['servers']) if s is not None}
    for t, kind, cid, agent, cls in events:
        if kind == 'arrive':
            arr[cid] = t
            arrive(d, t, cls)
        elif kind == 'start':
            began[cid] = t
            start(d, t, cls, agent, t - arr[cid])
        elif kind == 'hangup':
            hangup(d, t, cls, t - arr[cid])
        else:
            complete(d, t, cls, agent, t - began[cid])
    for k in LISTS:
        d[k] = [[round(r[0] - L, 6)] + r[1:] for r in d[k]]
    for a in d['agents']:
        if a['free_since'] is not None:
            a['free_since'] = round(a['free_since'] - L, 6)
    p = d['clock']['period'] + 1
    d['clock'] = {'day': d['clock']['day'], 'period': p, 'minutes': p * L}
    return d


KINDS = ('AP', 'AS', 'SP', 'SS', 'CP', 'CS', 'HP', 'HS')
WHAT = {'A': 'arrival', 'S': 'start', 'C': 'completion', 'H': 'hang-up'}
TYPE = {'P': 'Premium', 'S': 'Standard'}


def name(k, n=1):
    return f'{TYPE[k[1]]} {WHAT[k[0]]}' + ('s' if n > 1 else '')


def sequence(d):
    """All events of the day so far in order, as (time, kind). At one instant, starts come last."""
    s = [(t, 0, 'A' + c) for t, c in d['arrivals']] + [(r[0], 0, 'C' + r[1]) for r in d['completions']] + \
        [(r[0], 0, 'H' + r[1]) for r in d['hangups']] + \
        [(r[0], 1, 'S' + r[1]) for r in d['starts']]
    return [(t, k) for t, _, k in sorted(s)]


FEATURES = {**{f't_{k}': f'time since the last {name(k)} (min)' for k in KINDS},
            **{f'c_{a}_{b}': f'{name(a, 2)} since the last {name(b)}' for a in KINDS for b in KINDS if a != b}}


def features(seq, t):
    """Generic history quantities: 8 times and 56 counts. Counts start at the beginning of the day if there is none."""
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
