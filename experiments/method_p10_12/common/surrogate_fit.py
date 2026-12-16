"""Surrogate rules: fitting (harness side). See surrogate_rt.py for the runtime part and SURROGATES.md for the design.

  extract(P, records)          the decision instances of the recorded days, with features and the real choice
  fit_ladder(rows)             simple model (logistic regression), then medium (a shallow tree); the first whose
                               out-of-sample accuracy reaches the threshold is kept
  write(dest, cfg)             surrogate.py + surrogate.json for the builder

  python -I surrogate_fit.py <test folder> <dest> c1[,c2] [threshold]
                               (the loop of the staged arm) fits the named decision kinds on the test folder's
                               days 1-15 and writes them to <dest> (models already there are kept); prints the result

Out of sample: fitted on the odd days and scored on the even days, then the other way round (pooled). The model
given to the builder is refitted on all days. Nothing here looks at a candidate simulator: the instances and the real
choices come from the records alone.
"""
import json
import shutil
import sys
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import surrogate_rt as rt  # noqa: E402

THRESHOLD = 0.95
LADDER = ('linear', 'tree')
TREE_DEPTHS = range(1, 9)
GAP = 1e-6               # 'just before the next event' (the replay's time tolerance)


def config(P):
    n = P.N
    ab = bool(getattr(P, 'ABANDON', False) or getattr(P, 'BALK', False))   # balks are kept as abandonments (2026-12-11)
    classes = [str(v) for v in (P.ATTR_VALUES or ())]
    elig = {}
    for j in range(1, n + 1):
        if not classes:
            elig[str(j)] = None
            continue
        ok = [v for v, raw in zip(classes, P.ATTR_VALUES) if P.eligible(j, {P.ATTR: raw})]
        elig[str(j)] = None if len(ok) == len(classes) else ok
    kinds = ['A'] + [f'S{j}' for j in range(1, n + 1)] + [f'C{j}' for j in range(1, n + 1)] + (['H'] if ab else [])
    kinds2 = ([f'A_{v}' for v in classes] + [f'S{j}' for j in range(1, n + 1)] + [f'C{j}' for j in range(1, n + 1)]
              + ([f'H_{v}' for v in classes] if ab else [])) if classes else []
    return {'stations': list(P.STATIONS), 'station_of': list(P.STATION_OF), 'n': n, 'attr': P.ATTR,
            'classes': classes, 'eligible': elig, 'abandon': ab, 'kinds': kinds, 'kinds2': kinds2, 'models': {}}


def extract(P, records):
    """Decision instances, in the order a simulator meets them: at each recorded instant, after the events at that
    instant that are not starts, the servers are taken in order 1..N; a free server with a job it can serve waiting
    is a c1 instance (label: it started); a server that starts while two or more classes it can serve wait is also a
    c2 instance (label: the class taken); its start is applied before the next server is taken. Also, just before
    the next recorded event (GAP earlier), each free server with a job it can serve waiting is a c1 instance with label
    'did not start': the records show that it waited all through the interval, and these instances place the fitted
    splits on running times (waits, times since events) where the real system started."""
    from engine import replay      # the test folder's engine (common/ itself when run from here)
    rp = replay.Replay(P)
    period_len = replay.PERIOD_LEN
    rt.configure(config(P))
    c1, c2 = [], []
    for rec in records:
        R = rp.real_init(rec)
        steps = []
        for e in rec['log']:
            if steps and abs(e[0] - steps[-1][0]) < 1e-9:
                steps[-1][1].append(e)
            else:
                steps.append((e[0], [e]))
        ends = [t for t, _ in steps[1:]] + [period_len]
        for (t, entries), t_end in zip(steps, ends):
            for e in entries:
                if e[1] != 'start':
                    rp.apply(R, *e)
            starts = {e[3]: e for e in entries if e[1] == 'start'}
            for j in range(1, P.N + 1):
                if R['servers'][j - 1] is None:
                    st = rp.to_candidate(R, t)
                    queues = {k: st[k] for k in P.STATIONS}
                    day = rt.Day(st['today'])
                    if rt._el(queues, j):
                        c1.append({'day': rec['day'] + 1, 'y': str(j in starts),
                                   'f': rt.features_c1(queues, st['servers'], day, t, j)})
                    if j in starts and rt.CFG['classes']:
                        el = rt._el(queues, j)
                        present = {str(c.get(P.ATTR)) for c in el}
                        job = next(c for c in queues[P.STATIONS[P.STATION_OF[j - 1]]] if c['id'] == starts[j][2])
                        if len(present) >= 2:
                            c2.append({'day': rec['day'] + 1, 'y': str(job.get(P.ATTR)),
                                       'f': rt.features_c2(queues, st['servers'], day, t, j)})
                if j in starts:
                    rp.apply(R, *starts.pop(j))
            for e in starts.values():
                rp.apply(R, *e)
            # until the next recorded event nothing happened: a free server with a job it can serve waiting did not
            # start. One instance just before that event (where the running times are largest) records it.
            te = t_end - GAP
            if te > t + GAP:
                st = rp.to_candidate(R, te)
                queues = {k: st[k] for k in P.STATIONS}
                day = rt.Day(st['today'])
                for j in range(1, P.N + 1):
                    if R['servers'][j - 1] is None and rt._el(queues, j):
                        c1.append({'day': rec['day'] + 1, 'y': 'False', 'gap': True,
                                   'f': rt.features_c1(queues, st['servers'], day, te, j)})
    return {'c1': c1, 'c2': c2}


def columns(rows, kind):
    names = list(rows[0]['f'])
    cols = [f'server={j}' for j in sorted({r['f']['server'] for r in rows})]
    for nm in names:
        if nm == 'server':
            continue
        cols.append(nm)
        if any(r['f'][nm] is None for r in rows):
            cols.append(nm + ':none')
    return cols


def matrix(rows, cols):
    m = {'columns': cols}
    return np.array([rt.vector(r['f'], m) for r in rows], dtype=float)


def _fit_linear(X, y):
    from sklearn.linear_model import LogisticRegression
    mean, scale = X.mean(0), X.std(0)
    scale[scale == 0] = 1.0
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        clf = LogisticRegression(C=1.0, max_iter=5000).fit((X - mean) / scale, y)
    return {'kind': 'linear', 'classes': [str(c) for c in clf.classes_], 'mean': mean.tolist(),
            'scale': scale.tolist(), 'coef': clf.coef_.tolist(), 'intercept': clf.intercept_.tolist()}


def _running(cols):
    """The columns that grow with time while nothing happens (waits and times since events)."""
    return [not c.startswith('server=') and not c.endswith(':none') and (c in ('w', 'own_t') or c.startswith(('t_', 'w_')))
            for c in cols]


def _fit_tree(X, y, depth, cols):
    """A tree; a split on a running time is put just below the smallest value seen on its right (instead of halfway),
    so that, as time runs on, the model's decision changes at the earliest value at which the data show the change."""
    from sklearn.tree import DecisionTreeClassifier
    clf = DecisionTreeClassifier(max_depth=depth, min_samples_leaf=5, random_state=0).fit(X, y)
    t = clf.tree_
    thr = t.threshold.copy()
    run = _running(cols)
    path = clf.decision_path(X).tocsc()
    for n in range(t.node_count):
        f, r = t.feature[n], t.children_right[n]
        if t.children_left[n] != -1 and run[f]:
            idx = path[:, r].nonzero()[0]
            thr[n] = float(X[idx, f].min()) - 1e-7
    return {'kind': 'tree', 'depth': depth, 'classes': [str(c) for c in clf.classes_],
            'tree': {'left': t.children_left.tolist(), 'right': t.children_right.tolist(),
                     'feature': t.feature.tolist(), 'threshold': thr.tolist(),
                     'value': t.value[:, 0, :].tolist()}}


def _fit(kind, X, y, depth=None, cols=None):
    return _fit_linear(X, y) if kind == 'linear' else _fit_tree(X, y, depth, cols)


def _oos(kind, X, y, days, depth=None, cols=None):
    hit = 0
    for half in (0, 1):
        tr, te = days % 2 == half, days % 2 != half
        if len(set(y[tr])) < 2:
            pred = np.full(te.sum(), y[tr][0] if tr.any() else y[0])
        else:
            m = _fit(kind, X[tr], y[tr], depth, cols)
            pred = np.array([rt.predict(m, list(x)) for x in X[te]])
        hit += int((pred == y[te]).sum())
    return hit / len(y)


def fit_ladder(rows, threshold=THRESHOLD, ladder=LADDER):
    """Try each model class in turn; keep the first that reaches the threshold out of sample. Returns
    (model or None, the attempts with their accuracy)."""
    cols = columns(rows, None)
    X = matrix(rows, cols)
    y = np.array([r['y'] for r in rows])
    days = np.array([r['day'] for r in rows])
    vals, counts = np.unique(y, return_counts=True)
    base = float(counts.max() / len(y))
    tries = []
    for kind in ladder:
        if kind == 'tree':
            best = max(((_oos('tree', X, y, days, d, cols), d) for d in TREE_DEPTHS), key=lambda x: (x[0], -x[1]))
            acc, depth = best
        else:
            acc, depth = _oos('linear', X, y, days), None
        tries.append({'kind': kind, 'depth': depth, 'accuracy': acc})
        if acc >= threshold:
            if len(vals) == 1:          # one outcome only (2026-12-11, P1 balking c1): a constant, as a one-leaf tree
                kind, depth = 'tree', 1
            m = _fit(kind, X, y, depth, cols)
            m.update(columns=cols, accuracy=acc, baseline=base, n=len(rows),
                     in_sample=float(np.mean([rt.predict(m, list(x)) == yy for x, yy in zip(X, y)])))
            return m, tries, base
    return None, tries, base


def write(dest, cfg):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / 'surrogate_rt.py', dest / 'surrogate.py')
    (dest / 'surrogate.json').write_text(json.dumps(cfg), encoding='utf8')
    (dest / '__init__.py').write_text('', encoding='utf8')


def main():
    import pickle
    test, dest, kinds = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].split(',')
    threshold = float(sys.argv[4]) if len(sys.argv) > 4 else THRESHOLD
    sys.path.insert(0, str(test))
    import problem as P
    with open(test / 'data' / 'history.pkl', 'rb') as f:
        data = pickle.load(f)
    inst = extract(P, data['repair'])
    f = dest / 'surrogate.json'
    cfg = json.loads(f.read_text(encoding='utf8')) if f.exists() else config(P)
    out = {}
    for k in kinds:
        rows = inst.get(k) or []
        if not rows:
            out[k] = {'n': 0, 'kept': None, 'tries': [], 'note': 'no decision instances of this kind'}
            continue
        m, tries, base = fit_ladder(rows, threshold)
        out[k] = {'n': len(rows), 'majority': base, 'tries': tries, 'kept': None if m is None else m['kind'],
                  'accuracy': None if m is None else m['accuracy']}
        if m is not None:
            cfg['models'][k] = m
    if cfg['models']:
        write(dest, cfg)
    print(json.dumps(out))


if __name__ == '__main__':
    main()
