"""Estimate the input models of the call-centre simulator.

Input models (from the System description, *Input models*):
  1. Premium arrivals: piecewise-constant Poisson rate lambda_P[p], p = 0..15,
     MLE = (number of Premium arrivals in period p over all days) / (n_days * 30).
  2. Standard arrivals: same, lambda_S[p].
  3. Service times: Exp(mu), MLE mu = 1 / mean(all service requirements, both types).
"""
import json
import os
import sys

N_PERIODS = 16
PERIOD_MINUTES = 30.0

_HERE = os.path.dirname(os.path.abspath(__file__))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    hist_path = os.path.join(data_dir, 'history.jsonl')

    days = set()
    cnt_p = [0] * N_PERIODS
    cnt_s = [0] * N_PERIODS
    svc_sum = 0.0
    svc_n = 0

    with open(hist_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec['day'])
            p = int(rec['period'])
            cnt_p[p] += len(rec.get('arrivals_premium') or [])
            cnt_s[p] += len(rec.get('arrivals_standard') or [])
            for w in rec.get('service') or []:
                svc_sum += float(w)
                svc_n += 1

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days found in %s' % hist_path)
    if svc_n == 0:
        raise ValueError('no service requirements found in %s' % hist_path)

    exposure = n_days * PERIOD_MINUTES  # minutes of observation per period
    lambda_p = [c / exposure for c in cnt_p]
    lambda_s = [c / exposure for c in cnt_s]
    mu = 1.0 / (svc_sum / svc_n)

    return {
        'lambda_P': lambda_p,
        'lambda_S': lambda_s,
        'mu': mu,
        'n_days': n_days,
        'n_service': svc_n,
    }


if __name__ == '__main__':
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, '..', 'data')
    params = fit(data_dir)
    out_path = os.path.join(_HERE, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('wrote', out_path)
    print(json.dumps(params, indent=2))
