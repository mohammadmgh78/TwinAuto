"""Choose P03c's load: how clearly does the joint test separate the true rule from 'always 3 min'?

For one load multiplier, generate 15 days with the true rule, then run both the true rule
(cutoff ~ U(3,7) drawn per call) and the fixed 3-minute rule with the TRUE input models under all
8 configurations. Reports joint W2 + LOO-null p-value per configuration (and marginal W1 for
comparison). No estimation error is involved, so differences are due to the logic alone.

Usage (from the TwinAuto folder): python -I engine/calibrate_p03c.py --load 1.15
"""
import argparse
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'problems' / 'P03c_callcenter' / 'reference'))
import make_history as mh  # noqa: E402
import sim  # noqa: E402
from engine import joint, runner, stats  # noqa: E402

INPUTS = ('arrivals_premium', 'arrivals_standard', 'service')


class Cand:
    def __init__(self, logic):
        self.logic = logic

    def simulate_period(self, state, period, fixed, model, rng):
        return sim.simulate_period(state, period, fixed, dict(model, logic=self.logic), rng)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--load', type=float, required=True)
    ap.add_argument('--days', type=int, default=15)
    ap.add_argument('--R', type=int, default=100)
    ap.add_argument('--seed', type=int, default=2030)
    a = ap.parse_args()
    model = dict(sim.TRUE_MODEL, rates_p=a.load * sim._BASE_P, rates_s=a.load * sim._BASE_S)
    recs = mh.generate(a.days, a.seed, model)
    summ = mh.summarize(recs)
    y = np.array([r['y'] for r in recs])
    rng = np.random.default_rng(a.seed + 1)
    out = {'load': a.load, 'summary': summ, 'rows': []}
    for bits in itertools.product([0, 1], repeat=3):
        for logic in ('true', 'fixed3'):
            res = runner.run_config(Cand(logic), recs, bits, a.R, model, rng, INPUTS)
            U = joint.pit_pairs(res['reps'], y)
            w = joint.w2_joint(U)
            nul = joint.null_w2(joint.null_pool(res['reps']), 500, rng)
            w1 = [stats.w1_uniform(stats.randomized_pit(res['reps'][:, :, k], y[:, k], rng)) for k in range(2)]
            row = {'bits': list(bits), 'logic': logic, 'W2': round(w, 4), 'null_q95': round(float(np.quantile(nul, .95)), 4),
                   'p': round(float((1 + np.sum(nul >= w)) / 501), 4), 'W1_y1': round(w1[0], 4), 'W1_y2': round(w1[1], 4)}
            out['rows'].append(row)
            print(row, flush=True)
    p = ROOT / 'results' / 'P03c_calibration'
    p.mkdir(parents=True, exist_ok=True)
    (p / f'load_{a.load:.2f}.json').write_text(json.dumps(out, indent=1), encoding='utf8')
    print('summary', {k: round(v, 3) for k, v in summ.items()})


if __name__ == '__main__':
    main()
