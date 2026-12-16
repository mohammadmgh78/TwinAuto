"""Surrogate rules: the runtime part, shared by the harness (to fit) and the builder's simulator (to use).

A surrogate replaces one rule of the logic by a function of the state, fitted to the recorded decisions. Two kinds:

  c1  start or wait: a free server that could start one of the jobs it can serve waiting at its station either starts
      one now or waits. surrogate: start now?  and, if it waits, when it would start if nothing else happened.
  c2  which class: a server that starts while jobs of two or more classes it can serve wait. surrogate: which class.

The features are quantities of the state, the same for every system with these kinds of event (no rule is assumed):
the deciding server; how many jobs it can serve wait and their longest wait; the number waiting at each station; the
free servers; its time since its last completion, its completions today and the length of its last work spell; the
time since the last event of each kind; and for every ordered pair of kinds, the number of one since the last of the
other (for c2, arrivals and abandonments are counted by class, and the number waiting and longest wait are by class, with the difference of the longest waits for each pair of classes).

This file is copied into the builder's sim/surrogates/ together with surrogate.json (the system's constants and the
fitted models). The simulator uses it as described in its instructions:

    import surrogates.surrogate as sg          # (path as set up by the builder)
    day = sg.Day(state['today'])               # a copy of the day so far; update it at every event:
    day.arrive(t, id, cls) / day.start(t, server, id, wait) / day.complete(t, server, id, service) / day.abandon(t, id, cls)
    sg.start_now(queues, servers, day, t, j)   # c1: True = server j starts now
    sg.next_start(queues, servers, day, t, j)  # c1: minutes from t until it would start if nothing else happened, or None
    sg.which_class(queues, servers, day, t, j) # c2: the class server j takes

queues: {station name: [job, ...]} with each waiting job a dict with 'id', 'q' (time it joined that queue) and the
attribute (for example 'cls'); servers: a list of N entries, None if free. Times are minutes from the period start.
"""
import json
import math
from pathlib import Path

CFG = None          # constants and fitted models, set by load() or configure()


def configure(cfg):
    global CFG
    CFG = cfg


def load(path=None):
    configure(json.loads(Path(path or Path(__file__).with_name('surrogate.json')).read_text(encoding='utf8')))


# ---------------------------------------------------------------- the record of the day so far

class Day:
    """A private copy of `today` (never the caller's), updated at every event."""

    def __init__(self, today):
        self.arrivals = [list(r) for r in today.get('arrivals', [])]
        self.starts = [list(r) for r in today.get('starts', [])]
        self.completions = [list(r) for r in today.get('completions', [])]
        self.abandonments = [list(r) for r in today.get('abandonments', [])]

    def arrive(self, t, jid, attr=None):
        self.arrivals.append([t, jid, attr])

    def start(self, t, server, jid, wait):
        self.starts.append([t, server, jid, wait])

    def complete(self, t, server, jid, service):
        self.completions.append([t, server, jid, service])

    def abandon(self, t, jid, attr=None):
        self.abandonments.append([t, jid, attr])


def _seq(day, by_class):
    """The events of the day so far in time order (starts after other events at the same time), as kinds."""
    s = [(r[0], 0, f'A_{r[2]}' if by_class else 'A') for r in day.arrivals]
    s += [(r[0], 0, f'C{r[1]}') for r in day.completions] + [(r[0], 1, f'S{r[1]}') for r in day.starts]
    if CFG['abandon']:
        s += [(r[0], 0, f'H_{r[2]}' if by_class else 'H') for r in day.abandonments]
    return [(t, k) for t, _, k in sorted(s, key=lambda e: (e[0], e[1]))]


def _generic(seq, t, kinds, pre):
    last = {k: None for k in kinds}
    for i, (_, k) in enumerate(seq):
        if k in last:
            last[k] = i
    out = {f't{pre}_{k}': None if last[k] is None else t - seq[last[k]][0] for k in kinds}
    for b in kinds:
        n = dict.fromkeys(kinds, 0)
        for _, k in seq[0 if last[b] is None else last[b] + 1:]:
            if k in n:
                n[k] += 1
        for a in kinds:
            if a != b:
                out[f'c{pre}_{a}_{b}'] = n[a]
    return out


def _own(day, j, t):
    st = sorted((r[0], r[2]) for r in day.starts if r[1] == j)
    done = {r[2]: r[0] for r in day.completions if r[1] == j}
    h = [(s, done.get(i)) for s, i in st]
    fin = [x for x in h if x[1] is not None]
    out = {'own_t': None, 'own_n': len(fin), 'own_spell': None}
    if fin:
        out['own_t'] = t - fin[-1][1]
        k = max(i for i, x in enumerate(h) if x[1] is not None)
        sp = h[k][0]
        while k > 0 and h[k - 1][1] is not None and abs(h[k][0] - h[k - 1][1]) < 1e-6:
            k -= 1
            sp = h[k][0]
        out['own_spell'] = fin[-1][1] - sp
    return out


def eligible(j, job):
    """Server j may serve this job: it waits at j's station, and j serves its attribute value."""
    allowed = CFG['eligible'][str(j)]
    return allowed is None or str(job.get(CFG['attr'])) in allowed


def _el(queues, j):
    return [c for c in queues[CFG['stations'][CFG['station_of'][j - 1]]] if eligible(j, c)]


def features_c1(queues, servers, day, t, j):
    el = _el(queues, j)
    f = {'server': j, 'n': len(el), 'w': (t - min(c['q'] for c in el)) if el else None,
         **{f'q_{k}': len(queues[k]) for k in CFG['stations']},
         'free': sum(s is None for s in servers), **_own(day, j, t)}
    f.update(_generic(_seq(day, False), t, CFG['kinds'], ''))
    return f


def features_c2(queues, servers, day, t, j):
    el = _el(queues, j)
    f = {'server': j}
    for v in CFG['classes']:
        ev = [c for c in el if str(c.get(CFG['attr'])) == v]
        f[f'n_{v}'] = len(ev)
        f[f'w_{v}'] = (t - min(c['q'] for c in ev)) if ev else None
    if CFG.get('diffs', True):     # differences of the longest waits, for each pair of classes (None if one is absent)
        for a in CFG['classes']:
            for b in CFG['classes']:
                if a < b:
                    wa, wb = f[f'w_{a}'], f[f'w_{b}']
                    f[f'd_{a}_{b}'] = None if wa is None or wb is None else wa - wb
    f.update(_generic(_seq(day, True), t, CFG['kinds2'], '2'))
    return f


# ---------------------------------------------------------------- the models

def vector(feats, model):
    """The model's input vector: one-hot server, each numeric feature (None -> 0) and its 'missing' indicator."""
    x = []
    for name in model['columns']:
        if name.startswith('server='):
            x.append(1.0 if feats['server'] == int(name[7:]) else 0.0)
        elif name.endswith(':none'):
            x.append(1.0 if feats[name[:-5]] is None else 0.0)
        else:
            v = feats[name]
            x.append(0.0 if v is None else float(v))
    return x


def growth(feats, model):
    """d x / d t of each column while nothing happens: 1 for the times that are running, 0 otherwise."""
    out = []
    for name in model['columns']:
        run = (not name.startswith('server=') and not name.endswith(':none') and feats[name] is not None and
               (name in ('w', 'own_t') or name.startswith(('t_', 'w_'))))
        out.append(1.0 if run else 0.0)
    return out


def _scores(model, x):
    """Linear model: one score per class (a binary model has one score for the second class)."""
    if model['kind'] == 'linear':
        z = [(xi - m) / s for xi, m, s in zip(x, model['mean'], model['scale'])]
        return [b + sum(c * zi for c, zi in zip(row, z)) for row, b in zip(model['coef'], model['intercept'])]
    raise ValueError(model['kind'])


def _leaf(model, x):
    tr, node = model['tree'], 0
    while tr['left'][node] != -1:
        node = tr['left'][node] if x[tr['feature'][node]] <= tr['threshold'][node] else tr['right'][node]
    return node


def predict(model, x):
    """The most probable class (as a string)."""
    cls = model['classes']
    if model['kind'] == 'tree':
        v = model['tree']['value'][_leaf(model, x)]
        return cls[max(range(len(v)), key=lambda i: v[i])]
    s = _scores(model, x)
    if len(cls) == 2:
        return cls[1] if s[0] > 0 else cls[0]
    return cls[max(range(len(s)), key=lambda i: s[i])]


def _first_start(model, x, g):
    """Smallest d > 0 at which the c1 model says 'start' if every running time grows by d, or None."""
    yes = 'True'
    if model['kind'] == 'linear':
        z0 = _scores(model, x)[0]
        slope = sum(c * gi / s for c, gi, s in zip(model['coef'][0], g, model['scale']))
        if slope <= 0:
            return None
        d = -z0 / slope
        return max(d, 0.0) + 1e-7
    tr = model['tree']
    cuts = sorted({tr['threshold'][n] - x[tr['feature'][n]] for n in range(len(tr['left']))
                   if tr['left'][n] != -1 and g[tr['feature'][n]] > 0
                   and tr['threshold'][n] - x[tr['feature'][n]] >= 0})
    for c in cuts:
        d = c + 1e-8                 # the fitted splits on running times sit 1e-7 below the first value seen
        if predict(model, [xi + d * gi for xi, gi in zip(x, g)]) == yes:
            return d
    return None


def start_now(queues, servers, day, t, j):
    m = CFG['models']['c1']
    if not _el(queues, j):
        return False
    return predict(m, vector(features_c1(queues, servers, day, t, j), m)) == 'True'


def next_start(queues, servers, day, t, j):
    """Minutes from t until server j would start, if no other event happened before; None if never."""
    m = CFG['models']['c1']
    if not _el(queues, j):
        return None
    f = features_c1(queues, servers, day, t, j)
    return _first_start(m, vector(f, m), growth(f, m))


def which_class(queues, servers, day, t, j):
    """The class server j takes (as a string); with one class it can serve waiting, that class."""
    el = _el(queues, j)
    present = sorted({str(c.get(CFG['attr'])) for c in el})
    if len(present) < 2 or 'c2' not in CFG['models']:
        return present[0] if present else None
    m = CFG['models']['c2']
    c = predict(m, vector(features_c2(queues, servers, day, t, j), m))
    return c if c in present else present[0]


if Path(__file__).with_name('surrogate.json').exists():
    load()
