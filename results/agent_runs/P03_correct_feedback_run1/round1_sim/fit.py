"""Estimate input models for the call-center simulator."""
import json
import os
import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir. Returns JSON-serializable params.

    - Arrivals: per-class non-homogeneous Poisson process, piecewise constant rate per
      half-hour period (MLE = mean count / 30 min).
    - Service: lognormal (same for both classes), MLE on log durations.
    - Theta: daily supervisor parameter, U(3, 7) (given; not recorded in data).
    """
    rows = []
    with open(os.path.join(data_dir, 'history.jsonl')) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    cnt = {'P': np.zeros(N_PERIODS), 'S': np.zeros(N_PERIODS)}
    n = np.zeros(N_PERIODS)
    svc = []
    for r in rows:
        p = int(r['period'])
        n[p] += 1
        cnt['P'][p] += len(r['arrivals_premium'])
        cnt['S'][p] += len(r['arrivals_standard'])
        svc.extend(r['service'])
    nn = np.maximum(n, 1)
    rate_p = (cnt['P'] / nn / PERIOD_LEN).tolist()
    rate_s = (cnt['S'] / nn / PERIOD_LEN).tolist()
    ls = np.log(np.asarray(svc, dtype=float))
    ls = ls[np.isfinite(ls)]
    return {
        'rate_premium': rate_p,      # per minute, by period
        'rate_standard': rate_s,
        'service_mu': float(ls.mean()),
        'service_sigma': float(ls.std()),
        'theta_low': 3.0,
        'theta_high': 7.0,
        'threshold_slope': 0.5,
        'threshold_min': 1.0,
        'n_servers': 3,
        'period_len': PERIOD_LEN,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, '..', 'data'))
    with open(os.path.join(here, 'params.json'), 'w') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
