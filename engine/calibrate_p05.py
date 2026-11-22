"""Calibrate P05: does the joint test (7 configurations, full replay excluded) separate the true
mechanisms from the wrong description and from partial fixes? True input models, so differences
come from the logic only.

Variants (mechanisms M1-M7 in problems/P05_callcenter/reference/sim.py):
  true          all four mechanisms
  described     what the incorrect prompt says: fixed 3-min cutoff, no callbacks/reserve/long-wait
  cutoff_only   daily cutoff, nothing else
  no_<m>        true minus one mechanism
  p04_only      M1-M4 only (what a P04-style model would capture)

Usage (from the TwinAuto folder): python -I engine/calibrate_p05.py --load 0.75 --variant true
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'problems' / 'P05_callcenter' / 'reference'))
import make_history as mh  # noqa: E402
import sim  # noqa: E402
from engine import joint, runner  # noqa: E402
from engine.env_validate import stochastic_configs  # noqa: E402

INPUTS = ('arrivals_premium', 'arrivals_standard', 'service')
OFF = {'cutoff': 'fixed3', 'callbacks': False, 'reserve': False, 'long_wait': False,
       'abandon': False, 'slow3': False, 'brk': False}
VARIANTS = {
    'true': {},
    'described': OFF,
    'no_cutoff': {'cutoff': 'fixed3'},
    'no_callbacks': {'callbacks': False},
    'no_reserve': {'reserve': False},
    'no_longwait': {'long_wait': False},
    'no_abandon': {'abandon': False},
    'no_slow3': {'slow3': False},
    'no_brk': {'brk': False},
    'p04_only': {'abandon': False, 'slow3': False, 'brk': False},
}


class Cand:
    def __init__(self, mech):
        self.mech = mech

    def simulate_period(self, state, period, fixed, model, rng):
        return sim.simulate_period(state, period, fixed, dict(model, mech=self.mech), rng)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--load', type=float, required=True)
    ap.add_argument('--variant', required=True, choices=list(VARIANTS))
    ap.add_argument('--R', type=int, default=100)
    ap.add_argument('--seed', type=int, default=2032)
    a = ap.parse_args()
    model = dict(sim.TRUE_MODEL, rates_p=a.load * sim._BASE_P, rates_s=a.load * sim._BASE_S)
    recs = mh.generate(15, a.seed, model)
    y = np.array([r['y'] for r in recs])
    rng = np.random.default_rng(a.seed + 7)
    rows = []
    for bits in stochastic_configs('P03c'):  # same 3 input processes
        res = runner.run_config(Cand(VARIANTS[a.variant]), recs, bits, a.R, model, rng, INPUTS)
        w = joint.w2_joint(joint.pit_pairs(res['reps'], y))
        nul = joint.null_w2(joint.null_pool(res['reps']), 500, rng)
        rows.append({'bits': list(bits), 'W2': round(w, 4), 'q95': round(float(np.quantile(nul, .95)), 4),
                     'p': round(float((1 + np.sum(nul >= w)) / 501), 4)})
        print(rows[-1], flush=True)
    out = ROOT / 'results' / 'P05_calibration'
    out.mkdir(parents=True, exist_ok=True)
    (out / f'load{a.load:.2f}_{a.variant}.json').write_text(
        json.dumps({'load': a.load, 'variant': a.variant, 'summary': mh.summarize(recs), 'rows': rows}, indent=1),
        encoding='utf8')


if __name__ == '__main__':
    main()
