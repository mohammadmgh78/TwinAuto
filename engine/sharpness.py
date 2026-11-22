"""Sharpness and accuracy of a simulator's predictive distribution on held-out periods.

A calibration test (PIT / W2) is passed by any calibrated model, including a vague one. This
script adds, per configuration and output: CRPS (lower = more accurate and sharper), mean
predictive SD (sharpness) and 90% interval coverage. Run with the simulator's own parameters
(sim/params.json), R replications per period.

Usage (from the TwinAuto folder):
  python -I engine/sharpness.py --problem P05 --folder C:/TwinAutoRuns/<run> [--R 100] [--seed 7]
Writes results/agent_runs/<run>/sharpness.json
"""
import argparse
import json
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import runner  # noqa: E402
from engine.env_validate import load_agent_sim, stochastic_configs  # noqa: E402
from engine.problems import PROBLEMS, config_name  # noqa: E402


def crps(samples, y):
    s = samples[~np.isnan(samples)]
    if len(s) == 0 or np.isnan(y):
        return np.nan
    s = np.sort(s)
    n = len(s)
    # E|X - y| - 0.5 E|X - X'| with the sorted-sample identity for the second term
    e1 = np.mean(np.abs(s - y))
    e2 = np.sum((2 * np.arange(1, n + 1) - n - 1) * s) / (n * n)
    return float(e1 - e2)


def summarize(reps, y):
    out = {}
    for k, name in ((0, 'y1'), (1, 'y2')):
        c, sd, cov = [], [], []
        for t in range(len(y)):
            s = reps[t, :, k]
            s = s[~np.isnan(s)]
            if len(s) < 5 or np.isnan(y[t, k]):
                continue
            c.append(crps(s, y[t, k]))
            sd.append(float(np.std(s)))
            lo, hi = np.quantile(s, [0.05, 0.95])
            cov.append(float(lo <= y[t, k] <= hi))
        out[name] = {'crps': float(np.mean(c)), 'sd': float(np.mean(sd)), 'cover90': float(np.mean(cov)),
                     'n': len(c)}
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--problem', required=True, choices=list(PROBLEMS))
    ap.add_argument('--folder', required=True)
    ap.add_argument('--split', default='certify')
    ap.add_argument('--R', type=int, default=100)
    ap.add_argument('--seed', type=int, default=7)
    a = ap.parse_args()
    P = PROBLEMS[a.problem]
    with open(P['data'], 'rb') as f:
        records = pickle.load(f)[a.split]
    y = np.array([r['y'] for r in records], float)
    cand = load_agent_sim(a.folder)
    rng = np.random.default_rng(a.seed)
    rows = []
    for bits in stochastic_configs(a.problem):
        res = runner.run_config(cand, records, bits, a.R, None, rng, P['inputs'])
        rows.append({'config': config_name(a.problem, bits), 'bits': list(bits), **summarize(res['reps'], y)})
        print(rows[-1], flush=True)
    out = ROOT / 'results' / 'agent_runs' / Path(a.folder).name
    out.mkdir(parents=True, exist_ok=True)
    (out / 'sharpness.json').write_text(json.dumps({'problem': a.problem, 'split': a.split, 'R': a.R,
                                                    'rows': rows}, indent=1), encoding='utf8')


if __name__ == '__main__':
    main()
