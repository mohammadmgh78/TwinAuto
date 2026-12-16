"""Stage 2 of our procedure on an agent's model: the joint subtrace-conditional output test (logic_check/stage2.py),
with R = 100 runs per period and configuration and B = 30 subsamples for the importance.

The model folder holds sim/ with the builder's interface (simulate_period(state, period, fixed, rng)). Each input
process is fixed to its recorded values or simulated by the model's own fitted input model; every combination with
at least one process simulated is a configuration. Besides the stage-2 result, the report gives the mean marginal PIT
of each output per configuration (direction only; the decision rests on the joint test).

    python -I common/joint_test.py <problem> <model folder> <repair|certify> <out folder> [workers]
writes <out folder>/report.json and report.md
"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'logic_check'))
import stage2 as S2  # noqa: E402

R, B = 100, 30
SVC = [1, 2, 3]
SPEC = {'p08b': {'p': 'p08b', 'stations': ['queue'], 'procs': [['Arrivals', 'arr'], ['Service', SVC]]},
        'p09u': {'p': 'p09u', 'stations': ['queue'], 'procs': [['Arrivals', 'arr'], ['Service', SVC]]},
        'p10': {'p': 'p10', 'stations': ['queue'], 'procs': [['Arrivals', 'arr'], ['Service', SVC]]},
        'p11': {'p': 'p11', 'stations': ['triage_queue', 'doctor_queue'],
                'procs': [['Arrivals', 'arr'], ['Service', SVC]]},
        'p12': {'p': 'p12', 'stations': ['queue', 'pack_queue'],
                'procs': [['Arrivals', 'arr'], ['Pick', [1, 2]], ['Pack', [3]]]}}
NAMES = {'p08b': {'Arrivals': 'arrivals (with the class)', 'Service': 'service'},
         'p09u': {'Arrivals': 'arrivals', 'Service': 'service'},
         'p10': {'Arrivals': 'arrivals (with the job types)', 'Service': 'service'},
         'p11': {'Arrivals': 'arrivals (with the urgency)', 'Service': 'service (triage and consultations)'},
         'p12': {'Arrivals': 'arrivals (with the order sizes)', 'Pick': 'picking', 'Pack': 'packing'}}


def marginal_pit(reps, y, rng):
    """(T, 4) randomized marginal PIT of each output (NaN as -1, rounded as in the joint test)."""
    Y = np.round(np.where(np.isnan(reps), -1.0, reps), S2.DEC)
    yy = np.round(np.where(np.isnan(y), -1.0, y), S2.DEC)[:, None, :]
    lt, eq = (Y < yy).mean(1), (Y == yy).mean(1)
    return lt + rng.random(lt.shape) * eq


def run(p, folder, split, out, workers=3):
    S2.configure(SPEC[p])
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    reps, sim_sec = S2.simulate(Path(folder), split, R, out / 'tmp', workers=workers)
    t1 = time.time()
    y = S2.real_y(split)
    res = S2.analyse(reps, y, B=B)
    rng = np.random.default_rng(1)
    procs = [n for n, _ in SPEC[p]['procs']]
    rows = []
    for bits, v in res['configs'].items():
        mp = marginal_pit(reps[bits], y, rng)
        ok = ~np.isnan(y)
        rows.append({'bits': ''.join(map(str, bits)),
                     'simulated': [n for n, b in zip(procs, bits) if not b],
                     'recorded': [n for n, b in zip(procs, bits) if b],
                     'W': v['W2'], 'bound': v['null_q95'], 'p': v['p'], 'p_holm': v['p_holm'], 'reject': v['reject'],
                     'mean_pit': [float(mp[ok[:, k], k].mean()) for k in range(4)]})
    rep = {'problem': p, 'split': split, 'R': R, 'B': B, 'rows': rows, 'importance': res['importance'],
           'n_rejected': sum(r['reject'] for r in rows), 'periods': len(y),
           'sim_seconds_cpu': sim_sec, 'sim_wall_s': t1 - t0, 'analysis_wall_s': time.time() - t1,
           'seconds': time.time() - t0}
    (out / 'report.json').write_text(json.dumps(rep, indent=1))
    (out / 'report.md').write_text(markdown(p, rep), encoding='utf8')
    pickle.dump({b: v for b, v in reps.items()}, open(out / 'reps.pkl', 'wb'))
    return rep


def markdown(p, rep):
    nm = NAMES[p]
    days = 'days 1–15' if rep['split'] == 'repair' else 'days 16–30'
    md = ('### Stage 2. Input models in the whole model: joint output test\n\n'
          f"Data: {days} ({rep['periods']} periods); {rep['R']} runs of the model per period and configuration, each "
          'started from the recorded state at the start of the period. In a configuration, each input process is '
          'either recorded (fixed to the real values) or simulated (drawn from the fitted input model).\n\n'
          '| Configuration | Simulated | Recorded | W | 95% bound | p (Holm) | Rejected | mean PIT y1 | y2 | y3 | y4 |\n'
          '|---|---|---|---|---|---|---|---|---|---|---|\n')
    for i, r in enumerate(rep['rows'], 1):
        md += (f"| {i} | {', '.join(nm[x] for x in r['simulated'])} | "
               f"{', '.join(nm[x] for x in r['recorded']) or '–'} | {r['W']:.4f} | {r['bound']:.4f} | "
               f"{r['p_holm']:.3f} | {'**yes**' if r['reject'] else 'no'} | " +
               ' | '.join(f'{u:.3f}' for u in r['mean_pit']) + ' |\n')
    imp = rep['importance']
    md += ('\n**Importance shares** (how much of the distance W across configurations each part explains): ' +
           '; '.join(f"{nm.get(k, 'the logic' if k == 'Logic' else k)} {v:.1%}"
                     for k, v in sorted(imp.items(), key=lambda kv: -kv[1])) + '.\n\n')
    md += (f"**{rep['n_rejected']} of {len(rep['rows'])} configurations rejected.** Stage 2 passes when no configuration "
           'is rejected.\n')
    return md


if __name__ == '__main__':
    a = sys.argv[1:]
    r = run(a[0], a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 3)
    print(json.dumps({'n_rejected': r['n_rejected'], 'seconds': round(r['seconds'], 1),
                      'W': [round(x['W'], 4) for x in r['rows']], 'importance': r['importance']}))
