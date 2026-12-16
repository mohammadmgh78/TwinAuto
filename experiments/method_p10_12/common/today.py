"""The record of the day so far that every state carries under 'today' (raw events, no summaries).

  clock         {day, period, minutes}
  arrivals      [time, id, attribute]
  starts        [time, server, id, wait]
  completions   [time, server, id, service time]
  abandonments  [time, id, attribute]           (only in systems where jobs abandon)
  servers       for each server: {busy, last_completion}
Times are minutes from the current period start (negative before it); lists are oldest first.
"""
LISTS = ('arrivals', 'starts', 'completions', 'abandonments')


def new(day, n, abandon=False):
    d = {'clock': {'day': day, 'period': 0, 'minutes': 0.0}, 'arrivals': [], 'starts': [], 'completions': [],
         'servers': [{'busy': False, 'last_completion': None} for _ in range(n)]}
    if abandon:
        d['abandonments'] = []
    return d


def copy_today(d):
    out = {'clock': dict(d['clock'])}
    for k in LISTS:
        if k in d:
            out[k] = [list(r) for r in d[k]]
    out['servers'] = [dict(a) for a in d['servers']]
    return out


def copy_state(st, keys):
    out = {'next_id': st.get('next_id', 0)}
    for k in keys:
        out[k] = [dict(c) for c in st.get(k) or []]
    out['servers'] = [None if s is None else dict(s) for s in st['servers']]
    if 'today' in st:
        out['today'] = copy_today(st['today'])
    return out


def arrive(d, t, jid, attr):
    d['arrivals'].append([t, jid] if attr is None else [t, jid, attr])


def start(d, t, server, jid, wait):
    d['starts'].append([t, server, jid, max(wait, 0.0)])
    d['servers'][server - 1]['busy'] = True


def complete(d, t, server, jid, service):
    d['completions'].append([t, server, jid, service])
    d['servers'][server - 1] = {'busy': False, 'last_completion': t}


def abandon(d, t, jid, attr):
    d.setdefault('abandonments', []).append([t, jid, attr])


def advance(today, state, events, arrivals, attr, L=30.0):
    """The record at the start of the next period. state: the state at the period start; events: the period's events
    (time, kind, id, server); arrivals: the period's arrivals (dicts with 't', 'id' and the attribute `attr`)."""
    d = copy_today(today)
    q, began, att = {}, {}, {}
    for a in arrivals:
        att[a['id']] = a.get(attr) if attr else None
    for k, v in state.items():
        if k in ('servers', 'today', 'next_id'):
            continue
        for c in v:
            q[c['id']] = c['q']
            att.setdefault(c['id'], c.get(attr) if attr else None)
    for s in state['servers']:
        if s is not None:
            began[s['id']] = -s['elapsed']
    for t, kind, jid, srv in events:
        if kind == 'arrive':
            q[jid] = t
            arrive(d, t, jid, att.get(jid))
        elif kind == 'start':
            began[jid] = t
            start(d, t, srv, jid, t - q.get(jid, t))
        elif kind == 'abandon':
            abandon(d, t, jid, att.get(jid))
        elif kind == 'balk':                      # arrived and left at once
            arrive(d, t, jid, att.get(jid))
            abandon(d, t, jid, att.get(jid))
        else:
            complete(d, t, srv, jid, t - began.get(jid, t))
            q[jid] = t
    for k in LISTS:
        if k in d:
            d[k] = [[r[0] - L] + r[1:] for r in d[k]]
    for a in d['servers']:
        if a['last_completion'] is not None:
            a['last_completion'] -= L
    p = d['clock']['period'] + 1
    d['clock'] = {'day': d['clock']['day'], 'period': p, 'minutes': p * L}
    return d


def shift_state(end, L=30.0, keys=()):
    """The end state of a period in the next period's time frame (without 'today')."""
    out = {'next_id': end['next_id']}
    for k in keys:
        out[k] = [dict(c, arr=c['arr'] - L, q=c['q'] - L) for c in end[k]]
    out['servers'] = [None if s is None else dict(s, arr=s['arr'] - L, q=s['q'] - L) for s in end['servers']]
    return out
