"""Input-model fitting for the help-desk simulator.

Implements the *Input models* section of the System description:

* Arrivals: one Poisson rate lambda_p per half-hour period p (0..15), the MLE
  number of arrivals in period p over all days / total minutes of period p observed.
* Service: lognormal, T = exp(M + S*Z), Z standard normal. M and S are the MLE
  from all recorded service requirements: M = mean of ln T, and S = population
  standard deviation (divisor n) of ln T.

Only ``history.jsonl`` is read. ``events.csv`` is not used.
"""
import json
import math
import os
import sys

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, 'history.jsonl')

    arrival_counts = [0] * N_PERIODS
    exposure = [0.0] * N_PERIODS   # minutes observed per period
    log_service = []

    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec['period'])
            arrivals = rec.get('arrivals') or []
            arrival_counts[p] += len(arrivals)
            exposure[p] += PERIOD_MINUTES
            for s in rec.get('service') or []:
                s = float(s)
                if not s > 0:
                    raise ValueError(f'non-positive service requirement {s}; lognormal fit needs s > 0')
                log_service.append(math.log(s))

    for p in range(N_PERIODS):
        if exposure[p] <= 0:
            raise ValueError(f'no observed minutes for period {p}; cannot fit lambda_{p}')
    if len(log_service) < 2:
        raise ValueError('not enough service requirements to fit the lognormal')

    arrival_rate = [arrival_counts[p] / exposure[p] for p in range(N_PERIODS)]

    n = len(log_service)
    M = sum(log_service) / n
    S = math.sqrt(sum((x - M) ** 2 for x in log_service) / n)   # divisor n (MLE)
    if not S > 0:
        raise ValueError('fitted S is not positive')

    return {
        'arrival_rate': arrival_rate,          # customers per minute, index = period
        'service_M': M,                        # mean of ln(service)
        'service_S': S,                        # population SD of ln(service), > 0
        'service_dist': 'lognormal',
        'period_minutes': PERIOD_MINUTES,
        'n_periods': N_PERIODS,
        'counts': {
            'arrivals_per_period': arrival_counts,
            'minutes_per_period': exposure,
            'n_service': n,
        },
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(here), 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(f'wrote {out_path}')
    print(f"service M = {params['service_M']:.6f}, S = {params['service_S']:.6f} (lognormal)")
    for p, lam in enumerate(params['arrival_rate']):
        print(f'period {p:2d}: lambda = {lam:.6f} per min')
