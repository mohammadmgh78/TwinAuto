"""Stage 2 of the two-stage procedure (framework.pdf, Algorithm 7) for P1, balking version (2026-12-09).

Configurations z = (arrivals, service), 1 = fixed to the recorded subtrace, 0 = simulated from the fitted input model;
all-recorded is left out (the model is then deterministic). Per period, R runs from the recorded start state.

Joint test of the 4 outputs (y1, y2 mean wait Premium / Standard; y3, y4 balk share Premium / Standard):
  4-variate Rosenblatt PIT of the real output vector against a kernel density estimate of the R runs, order y1..y4:
    u_k = sum_r w_r(y_1..y_{k-1}) G_r(y_k)
  product kernel, Silverman bandwidths (d = 4). The outputs have atoms (a balk share of exactly 0, a mean wait of
  exactly 0, small fractions): a run value seen twice or more, or equal to the real value, is an atom and gets a point
  mass instead of a Gaussian kernel (mixed continuous / discrete kernel); at an atom the PIT is randomised
  (u = P(Y < y) + V P(Y = y)). The conditional weights w_r are the kernels of the earlier outputs at the real values
  (at an atom only the runs with that exact value count). Undefined outputs (NaN) are the atom -1.
  W2 distance between the T pooled points and a fixed T-point Halton set in [0,1]^4 (exact matching).
  Kernels are reflected at 0 (all outputs are >= 0).
  p-value from a leave-one-out null (as engine/joint.py): each of the R runs in turn is the stand-in reality, tested
  against the other R - 1 runs; no refits. The exact i.i.d.-uniform null was checked first and is not valid here: with
  R = 100 runs the 4-variate conditional PITs are not uniform enough (a correct model was rejected in 35-57% of
  pseudo-real trials at the 5% level). Holm over configurations.
Importance: B subsample W2 per configuration (80% of each period's runs, without replacement), the anchor rows (all
recorded with the real logic = the real system: a run of the model as reality against a subsample of its other runs), regression tree (common/attribution.py); factors Arrivals, Service, Logic.

    python -I logic_check/stage2.py sim <model folder> <set> <R> <bits> <out.pkl>
"""
import json
import pickle
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.special import ndtr
from scipy.stats import qmc

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'common'))
from diagnose import td, load  # noqa: E402
from attribution import build_dataset, tree_importance  # noqa: E402

# The problem spec (2026-12-09: generalised to P2-P5). procs = the input processes, each fixed or simulated as a whole:
# 'arr' = the arrivals, or a list of servers whose service times form one process. Default: P1 (p08b).
import itertools  # noqa: E402
SPEC = {'p': 'p08b', 'stations': ['queue'], 'procs': [['Arrivals', 'arr'], ['Service', [1, 2, 3]]]}
CONFIGS = FACTORS = STATIONS = DATA = None


def configure(spec):
    global SPEC, CONFIGS, FACTORS, STATIONS, DATA
    SPEC = spec
    K = len(spec['procs'])
    CONFIGS = tuple(b for b in itertools.product((0, 1), repeat=K) if not all(b))
    FACTORS = tuple(n for n, _ in spec['procs']) + ('Logic',)
    STATIONS = tuple(spec['stations'])
    DATA = ROOT / 'problems' / spec['p'] / 'data' / 'history.pkl'


configure(SPEC)


# ------------------------------------------------------------------------------------------------ simulation
def inputs_for(rec, bits):
    state = td.copy_state(rec['state'], STATIONS)
    fixed, svc = {'arrivals': None, 'service': None}, {}
    for b, (_, what) in zip(bits, SPEC['procs']):
        if what == 'arr':
            fixed['arrivals'] = [dict(a) for a in rec['arrivals']] if b else None
        elif b:
            svc.update({str(j): list(rec['service'].get(str(j), [])) for j in what})
    if svc:
        fixed['service'] = svc             # servers not listed draw their service from the model
    for j, s in enumerate(state['servers']):
        if s is not None and str(j + 1) not in svc:
            s['total'] = None              # the model may not use the recorded requirement of a job in service
    return state, fixed


def sim_main(folder, which, R, bits, out, spec=None):
    import os
    if spec:
        configure(json.loads(Path(spec).read_text()))
    data = pickle.load(open(DATA, 'rb'))[which]
    mod = load(Path(folder))          # folder = the model folder holding sim/
    os.chdir(Path(folder) / 'sim')
    t0 = time.time()
    reps = np.empty((len(data), R, 4))
    for t, rec in enumerate(data):
        rng = np.random.default_rng([2026, *bits, t])
        for r in range(R):
            st, fx = inputs_for(rec, bits)
            reps[t, r] = mod.simulate_period(st, rec['period'], fx, rng)['y']
    pickle.dump({'reps': reps, 'seconds': time.time() - t0}, open(out, 'wb'))


def simulate(folder, which, R, tmp, workers=3, configs=None):
    """Runs for every configuration (one subprocess each, so each model loads its own modules)."""
    configs = configs or CONFIGS
    tmp = Path(tmp).resolve()
    tmp.mkdir(parents=True, exist_ok=True)
    spec = tmp / 'spec.json'
    spec.write_text(json.dumps(SPEC))

    def one(bits):
        bs = ''.join(map(str, bits))
        out = tmp / f'{Path(folder).name}_{which}_{bs}.pkl'
        r = subprocess.run([sys.executable, '-I', __file__, 'sim', str(Path(folder).resolve()), which, str(R), bs,
                            str(out), str(spec)], capture_output=True, text=True, encoding='utf8')
        if r.returncode:
            raise RuntimeError(r.stderr[-3000:])
        return bits, pickle.load(open(out, 'rb'))
    with ThreadPoolExecutor(max_workers=workers) as ex:
        res = dict(ex.map(one, configs))
    return {b: v['reps'] for b, v in res.items()}, sum(v['seconds'] for v in res.values())


# ------------------------------------------------------------------------------------------------ joint PIT
def _bw(x, n):
    s = np.std(x) if len(x) > 1 else 0.0
    return max(s * (4.0 / (6.0 * max(n, 1))) ** (1 / 8), 1e-6 * (1 + abs(np.mean(x)) if len(x) else 1))


DEC = 4


def rosenblatt(Y, y, rng):
    """Y: (R, 4) runs, y: (4,) real outputs -> (4,) PIT values."""
    # ties are found after rounding to 1e-4: a learned threshold of 5.9999995 instead of 6 moves a start by 1e-6 min
    # or less, which an exact comparison would read as a different value (found on P5, 2026-12-09)
    Y, y = np.round(np.where(np.isnan(Y), -1.0, Y), DEC), np.round(np.where(np.isnan(y), -1.0, y), DEC)
    R, d = Y.shape
    w = np.full(R, 1.0 / R)
    u = np.empty(d)
    for k in range(d):
        col = Y[:, k]
        vals, cnt = np.unique(col, return_counts=True)
        atoms = set(vals[cnt >= 2].tolist())
        if np.any(col == y[k]):
            atoms.add(float(y[k]))
        is_atom = np.isin(col, list(atoms))
        cont = col[~is_atom]
        h = _bw(cont, len(cont))
        # kernels reflected at 0 (every output is >= 0), so no mass falls below 0
        G = np.where(is_atom, (col < y[k]).astype(float),
                     np.clip(ndtr((y[k] - col) / h) + ndtr((y[k] + col) / h) - 1.0, 0.0, 1.0) if y[k] >= 0 else 0.0)
        eq = is_atom & (col == y[k])
        u[k] = float(np.sum(w * G) + rng.random() * np.sum(w[eq]))
        if k == d - 1:
            break
        # weights for the next outputs: the kernel of output k at the real value
        if float(y[k]) in atoms:
            kern = (col == y[k]).astype(float)
        else:
            kern = np.where(is_atom, 0.0, np.exp(-0.5 * ((y[k] - col) / h) ** 2) + np.exp(-0.5 * ((y[k] + col) / h) ** 2))
        nw = w * kern
        if nw.sum() <= 0:                    # the real value is outside every kernel: keep the weights
            nw = w
        w = nw / nw.sum()
    return np.clip(u, 0.0, 1.0)


def pits(reps, y, rng, idx=None):
    T = len(y)
    return np.array([rosenblatt(reps[t] if idx is None else reps[t, idx[t]], y[t], rng) for t in range(T)])


_REF = {}


def w2(U):
    T = len(U)
    if T not in _REF:
        _REF[T] = qmc.Halton(d=4, seed=2026).random(T)
    ref = _REF[T]
    c = ((U[:, None, :] - ref[None, :, :]) ** 2).sum(axis=2)
    r, cc = linear_sum_assignment(c)
    return float(np.sqrt(c[r, cc].mean()))


_NULL = {}


def null(T, n=2000):
    if T not in _NULL:
        f = HERE / 'out_stage2' / f'null_T{T}.npy'
        if f.exists():
            _NULL[T] = np.load(f)
        else:
            rng = np.random.default_rng(7)
            _NULL[T] = np.array([w2(rng.random((T, 4))) for _ in range(n)])
            f.parent.mkdir(exist_ok=True)
            np.save(f, _NULL[T])
    return _NULL[T]


def null_draws(n_configs):
    """Draws of the null per configuration: the R leave-one-out draws when the smallest Holm p (n_configs / (draws + 1))
    is then below 0.05; with more configurations (P5: 7) 399 draws, else no configuration could ever be rejected."""
    return None if n_configs <= 3 else 399


def loo_null(reps, rng, n=None):
    """Leave-one-out null (as engine/joint.py in the paper): each run in turn stands in for reality and is tested
    against the other R - 1 runs of the same model; no refits. R draws of W2. With n > R, the further draws take a
    random run in EACH period as reality (tested against that period's other R - 1 runs): every period is simulated
    independently from its recorded start state, so this is the same null with more draws."""
    T, R = reps.shape[:2]
    out = [w2(pits(np.delete(reps, r, axis=1), reps[:, r], rng)) for r in range(R)]
    allr = np.arange(R)
    while n is not None and len(out) < n:
        r = rng.integers(R, size=T)
        y = reps[np.arange(T), r]
        out.append(w2(pits(reps, y, rng, idx=[np.delete(allr, k) for k in r])))
    return np.array(out)


def holm(p):
    order = np.argsort(p)
    adj, run = np.empty(len(p)), 0.0
    for i, j in enumerate(order):
        run = max(run, (len(p) - i) * p[j])
        adj[j] = min(run, 1.0)
    return adj


def _one_config(reps, y, B, rng, n_null):
    U = pits(reps, y, rng)
    W = w2(U)
    nl = loo_null(reps, rng, n_null)
    p = (1 + np.sum(nl >= W)) / (len(nl) + 1)
    R = reps.shape[1]
    m = int(0.8 * R)                         # subsamples without replacement (resampling with replacement would
    sub = lambda pool: rng.permutation(pool)[:m]              # duplicate runs, which the PIT reads as atoms)  # noqa
    wb = np.array([w2(pits(reps[:, sub(np.arange(R))], y, rng)) for _ in range(B)])
    anchor = []                              # the real system: a run of a correct model as reality, same subsample size
    for _ in range(B):
        r = int(rng.integers(R))
        anchor.append(w2(pits(reps[:, sub(np.delete(np.arange(R), r))], reps[:, r], rng)))
    return ({'W2': W, 'p': float(p), 'U': U, 'boot_mean': float(wb.mean()), 'null': nl,
             'null_q95': float(np.quantile(nl, 0.95)), 'mean_u': U.mean(0).tolist()}, wb, np.array(anchor))


def _one_config_seeded(a):
    reps, y, B, seed, n_null = a
    return _one_config(reps, y, B, np.random.default_rng(seed), n_null)


def analyse(reps_by, y, B=50, alpha=0.05, seed=0):
    """reps_by: {bits: (T, R, 4)}; y: (T, 4). Returns the stage-2 result."""
    rng = np.random.default_rng(seed)
    n_null = null_draws(len(reps_by))
    if n_null is None:                       # up to 3 configurations: one after the other, one random stream
        outs = [_one_config(reps, y, B, rng, None) for reps in reps_by.values()]
    else:                                    # more: one process and one random stream per configuration
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=min(len(reps_by), 7)) as ex:
            outs = list(ex.map(_one_config_seeded, [(reps, y, B, [seed, i], n_null)
                                                    for i, reps in enumerate(reps_by.values())]))
    res = {b: o[0] for b, o in zip(reps_by, outs)}
    wb = {b: o[1] for b, o in zip(reps_by, outs)}
    pooled = [o[2] for o in outs]
    keys = list(res)
    adj = holm(np.array([res[k]['p'] for k in keys]))
    for k, a in zip(keys, adj):
        res[k]['p_holm'], res[k]['reject'] = float(a), bool(a < alpha)
    # anchor: all recorded with the real logic is the real system itself, whose PIT points are i.i.d. uniform, so its
    # W2 follows the null distribution (in one dimension this is close to 0; with 4 outputs it is about 0.2)
    X, Wv = build_dataset(wb, B, include_logic=True)
    Wv[-B:] = rng.choice(np.concatenate(pooled), B)
    imp = tree_importance(X, Wv, list(FACTORS))
    return {'configs': res, 'importance': imp['importance'],
            'rejected': [k for k in keys if res[k]['reject']]}


def real_y(which):
    return np.array([r['y'] for r in pickle.load(open(DATA, 'rb'))[which]], float)


def model_with(logic_folder, inputs, dest):
    """A model folder = the logic model's folder with the input-model choices in config.json."""
    dest = Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(logic_folder, dest, ignore=shutil.ignore_patterns('__pycache__'))
    cf = dest / 'sim' / 'config.json'
    cfg = json.loads(cf.read_text()) if cf.exists() else {}
    cfg.update(inputs)
    cf.write_text(json.dumps(cfg))
    return dest


if __name__ == '__main__':
    if sys.argv[1] == 'sim':
        sim_main(sys.argv[2], sys.argv[3], int(sys.argv[4]), tuple(int(c) for c in sys.argv[5]), sys.argv[6],
                 sys.argv[7] if len(sys.argv) > 7 else None)
