"""Does accounting for input-parameter uncertainty cost detection power?

Runs a few planted faults on the main P01 history and compares the plain fitted-model test
(exact i.i.d. null) with the bootstrap ensemble plus calibrated null. A preview of E1, not E1.

Faults (applied to a fresh copy of the reference simulator):
  R1_ignored   overflow threshold 1: Server 2 takes any waiting customer (logic, the withheld rule)
  R1_wrong_2   overflow threshold 2 instead of 3 (logic, smaller)
  capacity_10  capacity 10 instead of 8 (logic, wrong parameter)
  service_+10% service mean 10% too high (input model)

Usage: python -I engine/power_check.py
"""
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import logic, runner, uncertainty  # noqa: E402
from engine.e0 import (DATA_PATH, EPS, GAMMA, N_BOOT, OUT_DIR, OUTPUTS, REF_PATH,  # noqa: E402
                       mh, subtrace_tests)

FAULTS = {
    'none':         ({}, 1.0),
    'R1_ignored':   ({'OVERFLOW_THRESHOLD': 1}, 1.0),
    'R1_wrong_2':   ({'OVERFLOW_THRESHOLD': 2}, 1.0),
    'capacity_10':  ({'CAPACITY': 10}, 1.0),
    'service_+10%': ({}, 1.10),
}


def faulty(model, mean_factor):
    if mean_factor == 1.0:
        return model
    shift = math.log(mean_factor)
    if isinstance(model, list):
        return [dict(m, mu=m['mu'] + shift) for m in model]
    return dict(model, mu=model['mu'] + shift)


def main(R=100, seed=11):
    with open(DATA_PATH, 'rb') as f:
        data = pickle.load(f)
    fitted = mh.fit_input_models(data['repair'])
    ens = uncertainty.day_bootstrap_models(data['repair'], mh.fit_input_models, N_BOOT,
                                           np.random.default_rng(seed))
    y = np.array([r['y'] for r in data['certify']])
    results = {}
    for name, (patch, factor) in FAULTS.items():
        cand = runner.load_candidate(REF_PATH)
        for k, v in patch.items():
            setattr(cand, k, v)
        y_rep, _ = runner.replay(cand, data['certify'], faulty(fitted, factor), np.random.default_rng(seed))
        ex = logic.exceedance_test(y, y_rep, EPS, GAMMA)
        res = {'logic_test_rho': ex['rho'].tolist(), 'logic_test_accept': ex['accept'].tolist()}
        for variant, model, cal in (('fitted', faulty(fitted, factor), False),
                                    ('bootstrap_calibrated', faulty(ens, factor), True)):
            rows = subtrace_tests(cand, data['certify'], model, R, np.random.default_rng(seed), calibrate=cal)
            res[variant] = [{'config': r['config'], 'output': OUTPUTS[r['output']][:2],
                             'p_holm': round(r['p_holm'], 4), 'reject': r['reject']} for r in rows]
        results[name] = res
        print(f"\n== {name}: logic test rho={np.round(ex['rho'], 3).tolist()} accept={ex['accept'].tolist()}")
        for variant in ('fitted', 'bootstrap_calibrated'):
            s = '  '.join(f"{''.join(map(str, r['config']))}/{r['output']}:{r['p_holm']:.3f}{'*' if r['reject'] else ''}"
                          for r in res[variant])
            print(f'  {variant:22s} {s}')
    with open(OUT_DIR / 'power_check.json', 'w') as f:
        json.dump(results, f, indent=1)


if __name__ == '__main__':
    main()
