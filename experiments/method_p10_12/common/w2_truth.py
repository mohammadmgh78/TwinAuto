"""Accuracy against the true model: multivariate Wasserstein distance of the outputs, period by period.

For every held-out period (days 16-30), both the candidate model and the true model (the problem's harness simulator
with TRUE_PARAMS, which generated the history) are started R times from the recorded state at the start of the
period, with every input simulated. Each gives R draws of the output vector (y1..y4). The distance of the period is the
exact Wasserstein-2 distance between the two empirical distributions (optimal assignment of the R draws, Euclidean
cost on outputs scaled by the true model's standard deviation of each output over all kept periods). The score of a
model is the mean over periods (lower is better).

Periods: a period is skipped when an output is undefined (NaN, e.g. no completed wait) in any draw of the true model.
The kept periods are the same for every model of a problem. In a kept period, an undefined output of the candidate
counts as the value -1 (as in the tests), so a model that fails to produce an output is penalised, not skipped.

Noise floor: the same distance between two independent sets of R draws of the true model.

CLI: python w2_truth.py <problem> <out.json> <name=model_folder> [<name=model_folder> ...]
     model_folder holds sim/ (simulator.py, params.json); the name 'TRUTH' is reserved for the floor.
"""
import importlib.util
import json
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'logic_check'))
import joint_test as J  # noqa: E402
import stage2 as S2  # noqa: E402

R = 100
SPLIT = 'certify'


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def draws(p, folder, seed):
    """(T, R, 4) outputs with every input simulated. folder=None: the true model."""
    S2.configure(J.SPEC[p])
    pdir = ROOT / 'problems' / p
    data = pickle.load(open(pdir / 'data' / 'history.pkl', 'rb'))[SPLIT]
    K = len(J.SPEC[p]['procs'])
    if folder is None:
        prob = _load(f'prob_{p}', pdir / 'problem.py')
        sim = _load(f'truth_{p}', pdir / 'harness' / 'simulator.py')
        call = lambda st, per, fx, rng: sim.simulate_period(st, per, fx, rng, params=prob.TRUE_PARAMS)  # noqa: E731
    else:
        sys.path.insert(0, str(Path(folder) / 'sim'))
        os.chdir(Path(folder) / 'sim')
        sim = _load(f'cand_{seed}', Path(folder) / 'sim' / 'simulator.py')
        call = sim.simulate_period
    out = np.empty((len(data), R, 4))
    for t, rec in enumerate(data):
        rng = np.random.default_rng([seed, t])
        for r in range(R):
            st, fx = S2.inputs_for(rec, tuple([0] * K))
            out[t, r] = call(st, rec['period'], fx, rng)['y']
    return out


def _job(args):
    p, folder, seed = args
    t0 = time.time()
    return draws(p, folder, seed), time.time() - t0


def w2(a, b):
    c = ((a[:, None, :] - b[None, :, :]) ** 2).sum(-1)
    i, j = linear_sum_assignment(c)
    return float(np.sqrt(c[i, j].mean()))


# the generator seed of each candidate, by name (the seeds of the comparison of 2026-12-11/12, which numbered the
# candidates first, twostage_rep1-3, reviewc_rep1-3, twofix_rep1-3 from 100); any other name gets 200 + its position
SEED_OF = {'first': 100, **{f'{arm}_rep{k}': 101 + 3 * a + k - 1 for a, arm in enumerate(('twostage', 'reviewc', 'twofix'))
                            for k in (1, 2, 3)}}


def score(p, models, out, workers=6):
    jobs = [(p, None, 11), (p, None, 12)] + [(p, f, SEED_OF.get(name, 200 + i))
                                             for i, (name, f) in enumerate(models.items())]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(_job, jobs))
    t1, t2 = res[0][0], res[1][0]
    keep = ~np.isnan(t1).any(axis=(1, 2)) & ~np.isnan(t2).any(axis=(1, 2))
    sd = np.concatenate([t1[keep], t2[keep]]).reshape(-1, 4).std(0)
    sd[sd == 0] = 1.0

    def dist(x, ref):
        x = np.where(np.isnan(x), -1.0, x)
        return [w2(x[t] / sd, ref[t] / sd) for t in np.flatnonzero(keep)]

    rep = {'problem': p, 'R': R, 'split': SPLIT, 'periods': int(len(keep)), 'kept': int(keep.sum()),
           'scale_sd': sd.round(4).tolist()}
    floor = dist(t2, t1)
    rep['TRUTH'] = {'mean': float(np.mean(floor)), 'median': float(np.median(floor)), 'seconds': res[1][1]}
    for (name, _), (x, sec) in zip(models.items(), res[2:]):
        d = dist(x, t1)
        rep[name] = {'mean': float(np.mean(d)), 'median': float(np.median(d)), 'seconds': sec,
                     'undefined_share': float(np.isnan(x[keep]).mean()), 'per_period': np.round(d, 4).tolist()}
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(rep, indent=1))
    return rep


if __name__ == '__main__':
    p, out = sys.argv[1], sys.argv[2]
    models = dict(a.split('=', 1) for a in sys.argv[3:])
    rep = score(p, models, out)
    print(p, f"kept {rep['kept']}/{rep['periods']} periods; floor {rep['TRUTH']['mean']:.3f}")
    for k in models:
        print(f"  {k}: {rep[k]['mean']:.3f} (undefined share {rep[k]['undefined_share']:.3f})")
