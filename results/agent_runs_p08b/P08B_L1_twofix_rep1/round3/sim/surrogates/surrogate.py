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
import bisect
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
    """A private copy of `today` (never the caller's), updated at every event.

    What the features need from the day (the ordered events, the last event of each kind and the counts since, each
    server's history) is computed once after each change and kept until the next one, so calls between two events
    cost little. The values are exactly those computed from scratch."""

    def __init__(self, today):
        self.arrivals = [list(r) for r in today.get('arrivals', [])]
        self.starts = [list(r) for r in today.get('starts', [])]
        self.completions = [list(r) for r in today.get('completions', [])]
        self.abandonments = [list(r) for r in today.get('abandonments', [])]
        self._v, self._cache = 0, {}

    def arrive(self, t, jid, attr=None):
        self.arrivals.append([t, jid, attr])
        self._v += 1

    def start(self, t, server, jid, wait):
        self.starts.append([t, server, jid, wait])
        self._v += 1

    def complete(self, t, server, jid, service):
        self.completions.append([t, server, jid, service])
        self._v += 1

    def abandon(self, t, jid, attr=None):
        self.abandonments.append([t, jid, attr])
        self._v += 1

    def cached(self, key, fn):
        """fn() for the day as it is now; recomputed only after the day changed."""
        ver = (self._v, len(self.arrivals), len(self.starts), len(self.completions), len(self.abandonments))
        hit = self._cache.get(key)
        if hit is None or hit[0] != ver:
            hit = (ver, fn())
            self._cache[key] = hit
        return hit[1]


def _kind(cat, r, by_class):
    if cat == 0:
        return f'A_{r[2]}' if by_class else 'A'
    if cat == 1:
        return f'C{r[1]}'
    if cat == 2:
        return f'S{r[1]}'
    return f'H_{r[2]}' if by_class else 'H'


class _Seq:
    """The events of the day in time order (starts after the other events at the same time; otherwise arrivals,
    completions, starts, abandonments, each in record order), with the last event of each kind and, for each kind b,
    the number of each kind since the last b. A new event later than all others is added in constant time; any other
    change rebuilds from scratch, so the result is always that of sorting the whole day."""

    def __init__(self, by_class, kinds):
        self.by_class, self.kinds = by_class, list(kinds)
        self.keys, self.seq, self.done = [], [], [0, 0, 0, 0]
        self._rebuild()

    def _rebuild(self):
        ks = set(self.kinds)
        self.last = {k: None for k in self.kinds}
        for i, (_, k) in enumerate(self.seq):
            if k in ks:
                self.last[k] = i
        self.n = {}
        for b in self.kinds:
            n = dict.fromkeys(self.kinds, 0)
            for _, k in self.seq[0 if self.last[b] is None else self.last[b] + 1:]:
                if k in n:
                    n[k] += 1
            self.n[b] = n

    def update(self, day):
        lists = (day.arrivals, day.completions, day.starts, day.abandonments if CFG['abandon'] else [])
        new = []
        for cat, rows in enumerate(lists):
            for i in range(self.done[cat], len(rows)):
                r = rows[i]
                new.append(((r[0], 1 if cat == 2 else 0, cat, i), _kind(cat, r, self.by_class)))
            self.done[cat] = len(rows)
        if not new:
            return
        new.sort(key=lambda e: e[0])
        dirty = False
        for key, k in new:
            if not self.keys or key > self.keys[-1]:
                self.keys.append(key)
                self.seq.append((key[0], k))
                if not dirty and k in self.last:
                    self.last[k] = len(self.seq) - 1
                    for b in self.kinds:
                        if b == k:
                            self.n[b] = dict.fromkeys(self.kinds, 0)
                        else:
                            self.n[b][k] += 1
            else:
                i = bisect.bisect(self.keys, key)
                self.keys.insert(i, key)
                self.seq.insert(i, (key[0], k))
                dirty = True
        if dirty:
            self._rebuild()


def _state(day, by_class, kinds):
    key = ('seqstate', by_class, tuple(kinds))
    st = day._cache.get(key)
    if st is None:
        st = _Seq(by_class, kinds)
        day._cache[key] = st
    st.update(day)
    return st


def _seq(day, by_class):
    """The events of the day so far in time order (starts after other events at the same time), as kinds."""
    kinds = CFG['kinds2'] if by_class else CFG['kinds']
    return list(_state(day, by_class, kinds).seq)


def _generic(day, by_class, t, kinds, pre, counts=True):
    st = _state(day, by_class, kinds)
    out = {f't{pre}_{k}': None if st.last[k] is None else t - st.seq[st.last[k]][0] for k in kinds}
    if counts:
        for b in kinds:
            n = st.n[b]
            for a in kinds:
                if a != b:
                    out[f'c{pre}_{a}_{b}'] = n[a]
    return out


def _own(day, j, t):
    def build():
        st = sorted((r[0], r[2]) for r in day.starts if r[1] == j)
        done = {r[2]: r[0] for r in day.completions if r[1] == j}
        h = [(s, done.get(i)) for s, i in st]
        fin = [x for x in h if x[1] is not None]
        if not fin:
            return len(fin), None, None
        k = max(i for i, x in enumerate(h) if x[1] is not None)
        sp = h[k][0]
        while k > 0 and h[k - 1][1] is not None and abs(h[k][0] - h[k - 1][1]) < 1e-6:
            k -= 1
            sp = h[k][0]
        return len(fin), fin[-1][1], fin[-1][1] - sp
    n, last, spell = day.cached(('own', j), build)
    return {'own_t': None if last is None else t - last, 'own_n': n, 'own_spell': spell}


def eligible(j, job):
    """Server j may serve this job: it waits at j's station, and j serves its attribute value."""
    allowed = CFG['eligible'][str(j)]
    return allowed is None or str(job.get(CFG['attr'])) in allowed


def _el(queues, j):
    return [c for c in queues[CFG['stations'][CFG['station_of'][j - 1]]] if eligible(j, c)]


def features_c1(queues, servers, day, t, j, need=None):
    """All c1 features; with `need` (a set of feature names), only the groups that contain one of them (the values
    are the same either way)."""
    el = _el(queues, j)
    f = {'server': j, 'n': len(el), 'w': (t - min(c['q'] for c in el)) if el else None,
         **{f'q_{k}': len(queues[k]) for k in CFG['stations']}, 'free': sum(s is None for s in servers)}
    if need is None or need & {'own_t', 'own_n', 'own_spell'}:
        f.update(_own(day, j, t))
    if need is None or any(x.startswith(('t_', 'c_')) for x in need):
        f.update(_generic(day, False, t, CFG['kinds'], '', counts=need is None or any(x.startswith('c_') for x in need)))
    return f


def features_c2(queues, servers, day, t, j, need=None):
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
    if need is None or any(x.startswith(('t2_', 'c2_')) for x in need):
        f.update(_generic(day, True, t, CFG['kinds2'], '2', counts=need is None or any(x.startswith('c2_') for x in need)))
    return f


# ---------------------------------------------------------------- the models

_PLANS = {}


def _plan(model):
    """For each column the model uses: (index, kind, feature name or server number, runs with time). A tree uses
    only the columns it splits on; every other entry of the vector stays 0 and is never read."""
    key = id(model)
    fitted = 'kind' in model          # while fitting, `model` is only {'columns': ...}: every column, not kept
    if not fitted or key not in _PLANS:
        cols = model['columns']
        if model.get('kind') == 'tree':
            tr = model['tree']
            used = sorted({tr['feature'][n] for n in range(len(tr['left'])) if tr['left'][n] != -1})
        else:
            used = range(len(cols))
        plan = []
        for i in used:
            name = cols[i]
            if name.startswith('server='):
                plan.append((i, 's', int(name[7:]), False))
            elif name.endswith(':none'):
                plan.append((i, 'n', name[:-5], False))
            else:
                plan.append((i, 'v', name, name in ('w', 'own_t') or name.startswith(('t_', 'w_'))))
        need = {p[2] for p in plan if p[1] != 's'}
        if not fitted:
            return plan, need
        _PLANS[key] = (model, plan, need)       # the model is kept so that its id is not reused
    return _PLANS[key][1:]


def vector(feats, model):
    """The model's input vector: one-hot server, each numeric feature (None -> 0) and its 'missing' indicator."""
    x = [0.0] * len(model['columns'])
    for i, kind, name, _ in _plan(model)[0]:
        if kind == 's':
            x[i] = 1.0 if feats['server'] == name else 0.0
        elif kind == 'n':
            x[i] = 1.0 if feats[name] is None else 0.0
        else:
            v = feats[name]
            x[i] = 0.0 if v is None else float(v)
    return x


def growth(feats, model):
    """d x / d t of each column while nothing happens: 1 for the times that are running, 0 otherwise."""
    g = [0.0] * len(model['columns'])
    for i, kind, name, runs in _plan(model)[0]:
        if kind == 'v' and runs and feats[name] is not None:
            g[i] = 1.0
    return g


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
    return predict(m, vector(features_c1(queues, servers, day, t, j, _plan(m)[1]), m)) == 'True'


def next_start(queues, servers, day, t, j):
    """Minutes from t until server j would start, if no other event happened before; None if never."""
    m = CFG['models']['c1']
    if not _el(queues, j):
        return None
    f = features_c1(queues, servers, day, t, j, _plan(m)[1])
    return _first_start(m, vector(f, m), growth(f, m))


def which_class(queues, servers, day, t, j):
    """The class server j takes (as a string); with one class it can serve waiting, that class."""
    el = _el(queues, j)
    present = sorted({str(c.get(CFG['attr'])) for c in el})
    if len(present) < 2 or 'c2' not in CFG['models']:
        return present[0] if present else None
    m = CFG['models']['c2']
    c = predict(m, vector(features_c2(queues, servers, day, t, j, _plan(m)[1]), m))
    return c if c in present else present[0]


if Path(__file__).with_name('surrogate.json').exists():
    load()
