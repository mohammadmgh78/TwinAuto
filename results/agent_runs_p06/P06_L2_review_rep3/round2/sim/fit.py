"""Estimate the input models of the call-centre simulator.

Input models (CLAUDE.md, System description, Input models):
  1. Premium arrivals: Poisson, piecewise constant over the 16 periods.
     lambda_P_p = (Premium arrivals in period p, summed over days) / (30 * number of days)
  2. Standard arrivals: same form, lambda_S_p fitted from Standard arrivals.
  3. Service requirements: lognormal(m, s), shared by all.
     m = mean of ln(x), s = sample standard deviation (ddof=1) of ln(x),
     over every value x in all `service` lists in the history.
"""
import json
import math
import os

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Only data/history.jsonl is used: arrival times and service requirements are
    recorded inputs. The event log and the recorded states are not used.
    Return a JSON-serializable dict of parameters.
    """
    hist_path = os.path.join(os.fspath(data_dir), 'history.jsonl')

    days = set()
    count_p = [0] * N_PERIODS
    count_s = [0] * N_PERIODS
    log_service = []

    with open(hist_path, encoding='utf-8') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec['day'])
            p = int(rec['period'])
            count_p[p] += len(rec.get('arrivals_premium') or [])
            count_s[p] += len(rec.get('arrivals_standard') or [])
            for s in rec.get('service') or []:
                x = float(s)
                if x <= 0:
                    raise ValueError(f'non-positive service requirement {x} in {hist_path}')
                log_service.append(math.log(x))

    n_days = len(days)
    if n_days == 0:
        raise ValueError(f'no days found in {hist_path}')
    n_service = len(log_service)
    if n_service < 2:
        raise ValueError(f'need at least 2 service requirements in {hist_path}')

    lambda_p = [c / (PERIOD_MINUTES * n_days) for c in count_p]
    lambda_s = [c / (PERIOD_MINUTES * n_days) for c in count_s]
    m = sum(log_service) / n_service
    s = math.sqrt(sum((v - m) ** 2 for v in log_service) / (n_service - 1))

    return {
        'lambda_P': [float(x) for x in lambda_p],
        'lambda_S': [float(x) for x in lambda_s],
        'service_dist': 'lognormal',
        'm': float(m),
        's': float(s),
        'n_days': int(n_days),
        'n_service': int(n_service),
        'period_minutes': PERIOD_MINUTES,
    }


if __name__ == '__main__':
    import sys

    data = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
    params = fit(data)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'params.json')
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump(params, fh, indent=2)
    print(json.dumps(params, indent=2))
