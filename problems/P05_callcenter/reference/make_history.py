"""Generate P05's history from the reference simulator (hidden callback flags kept internally,
removed from the recorded state).

Usage: python -I make_history.py [--days 30] [--repair-days 15] [--seed 2032] [--load L]
"""
import argparse
import copy
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sim  # noqa: E402

N_PERIODS = 16


def generate(days, seed, model=None):
    model = sim.TRUE_MODEL if model is None else model
    rng = np.random.default_rng(seed)
    records = []
    for d in range(days):
        theta = rng.uniform(sim.THETA_LO, sim.THETA_HI)  # never recorded in the data given to agents
        day_model = dict(model, theta_day=theta)
        state = sim.empty_state()
        for p in range(N_PERIODS):
            fixed = {'arrivals_premium': None, 'arrivals_standard': None, 'service': None}
            out = sim.simulate_period(copy.deepcopy(state), p, fixed, day_model, rng)
            records.append({'day': d, 'period': p, 'state': sim.strip_hidden(state),
                            'arrivals_premium': out['arrivals_premium'],
                            'arrivals_standard': out['arrivals_standard'],
                            'service': out['service_used'], 'y': out['y'],
                            'log': out['log'], 'theta_day': theta, 'n_abandon': out['n_abandon']})
            state = out['end_state']
    return records


def fit_input_models(records):
    rates_p = np.array([np.mean([len(r['arrivals_premium']) for r in records if r['period'] == p])
                        for p in range(N_PERIODS)]) / sim.PERIOD_LEN
    rates_s = np.array([np.mean([len(r['arrivals_standard']) for r in records if r['period'] == p])
                        for p in range(N_PERIODS)]) / sim.PERIOD_LEN
    logs = np.log(np.concatenate([r['service'] for r in records]))
    return {'rates_p': rates_p, 'rates_s': rates_s, 'mu': float(logs.mean()), 'sigma': float(logs.std())}


def summarize(records):
    y = np.array([r['y'] for r in records])
    return {'periods': len(records),
            'Y1_premium_wait_mean': float(np.nanmean(y[:, 0])), 'Y1_nan': int(np.isnan(y[:, 0]).sum()),
            'Y2_standard_wait_mean': float(np.nanmean(y[:, 1])), 'Y2_nan': int(np.isnan(y[:, 1]).sum()),
            'max_queue_at_period_start': int(max(len(r['state']['queue']) for r in records)),
            'abandon_frac': float(sum(r.get('n_abandon', 0) for r in records) / max(1, sum(len(r['arrivals_standard']) for r in records)))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=30)
    ap.add_argument('--repair-days', type=int, default=15)
    ap.add_argument('--seed', type=int, default=2032)
    ap.add_argument('--out', default=str(Path(__file__).resolve().parent.parent / 'data' / 'history.pkl'))
    a = ap.parse_args()
    records = generate(a.days, a.seed)
    repair = [r for r in records if r['day'] < a.repair_days]
    certify = [r for r in records if r['day'] >= a.repair_days]
    data = {'repair': repair, 'certify': certify, 'fitted_model': fit_input_models(repair),
            'true_model': sim.TRUE_MODEL, 'seed': a.seed}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'wb') as f:
        pickle.dump(data, f)
    print(f'saved {len(records)} periods to {a.out}')
    for name, recs in (('repair', repair), ('certify', certify)):
        print(name, {k: round(v, 3) for k, v in summarize(recs).items()})


if __name__ == '__main__':
    main()
