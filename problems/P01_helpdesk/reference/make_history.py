"""Generate P01's historical data from the reference simulator and fit input models.

Usage:  python -I make_history.py [--days 30] [--repair-days 15] [--seed 2026] [--out ../data/history.pkl]

Each record holds one 30-minute period: the start state (with full service requirements of
jobs in service), the arrival and service traces, outputs and the event log. Days start empty.
Input models are fitted on repair days only; certification days are never used for fitting.
"""
import argparse
import copy
import math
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
        state = sim.empty_state()
        for p in range(N_PERIODS):
            out = sim.simulate_period(copy.deepcopy(state), p, {'arrivals': None, 'service': None},
                                      model, rng)
            records.append({'day': d, 'period': p, 'state': copy.deepcopy(state),
                            'arrivals': out['arrivals_used'], 'service': out['service_used'],
                            'y': out['y'], 'n_balk': out['n_balk'], 'log': out['log']})
            state = out['end_state']
    return records


def fit_input_models(records):
    """Arrival rate per period of day from counts (including balks); lognormal MLE for service."""
    rates = np.zeros(N_PERIODS)
    for p in range(N_PERIODS):
        counts = [len(r['arrivals']) for r in records if r['period'] == p]
        rates[p] = np.mean(counts) / sim.PERIOD_LEN
    svc = np.concatenate([r['service'] for r in records])
    logs = np.log(svc)
    return {'rates': rates, 'mu': float(logs.mean()), 'sigma': float(logs.std())}


def summarize(records):
    y = np.array([r['y'] for r in records])
    s2_active = y[:, 1] > 0
    return {
        'periods': len(records),
        'Y1_mean': float(np.nanmean(y[:, 0])), 'Y1_sd': float(np.nanstd(y[:, 0])),
        'Y1_nan': int(np.isnan(y[:, 0]).sum()),
        'Y2_mean': float(y[:, 1].mean()),
        'share_periods_S2_active': float(s2_active.mean()),
        'balk_rate': sum(r['n_balk'] for r in records) / max(1, sum(len(r['arrivals']) for r in records)),
        'share_periods_with_balk': float(np.mean([r['n_balk'] > 0 for r in records])),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--days', type=int, default=30)
    ap.add_argument('--repair-days', type=int, default=15)
    ap.add_argument('--seed', type=int, default=2026)
    ap.add_argument('--out', default=str(Path(__file__).resolve().parent.parent / 'data' / 'history.pkl'))
    a = ap.parse_args()

    records = generate(a.days, a.seed)
    repair = [r for r in records if r['day'] < a.repair_days]
    certify = [r for r in records if r['day'] >= a.repair_days]
    fitted = fit_input_models(repair)
    data = {'repair': repair, 'certify': certify, 'fitted_model': fitted,
            'true_model': sim.TRUE_MODEL, 'seed': a.seed}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    with open(a.out, 'wb') as f:
        pickle.dump(data, f)

    print(f'saved {len(records)} periods to {a.out}')
    for name, recs in [('repair', repair), ('certify', certify)]:
        print(name, {k: round(v, 3) if isinstance(v, float) else v for k, v in summarize(recs).items()})
    t = sim.TRUE_MODEL
    print('fitted service mu/sigma: %.3f/%.3f (true %.3f/%.3f)' % (fitted['mu'], fitted['sigma'], t['mu'], t['sigma']))
    print('fitted rates:', np.round(fitted['rates'], 3))
    print('true rates:  ', t['rates'])


if __name__ == '__main__':
    main()
