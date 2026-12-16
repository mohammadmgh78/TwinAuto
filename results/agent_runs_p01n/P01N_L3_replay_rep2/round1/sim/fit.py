"""Input-model fitting for the help-desk simulator.

Implements the *Input models* section of the System description:

* Arrivals: one Poisson rate lambda_p per half-hour period p (0..15), the MLE
  number of arrivals in period p over all days / total minutes of period p observed.
* Service: one exponential rate mu, the MLE 1 / sample mean over all recorded
  service requirements.

Only ``history.jsonl`` is read. ``events.csv`` is not used.
"""
import json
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
    n_service = 0
    sum_service = 0.0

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
                n_service += 1
                sum_service += float(s)

    for p in range(N_PERIODS):
        if exposure[p] <= 0:
            raise ValueError(f'no observed minutes for period {p}; cannot fit lambda_{p}')
    if n_service == 0 or sum_service <= 0:
        raise ValueError('no positive service requirements found; cannot fit mu')

    arrival_rate = [arrival_counts[p] / exposure[p] for p in range(N_PERIODS)]
    service_rate = n_service / sum_service

    return {
        'arrival_rate': arrival_rate,          # customers per minute, index = period
        'service_rate': service_rate,          # mu, per minute (exponential)
        'period_minutes': PERIOD_MINUTES,
        'n_periods': N_PERIODS,
        'counts': {
            'arrivals_per_period': arrival_counts,
            'minutes_per_period': exposure,
            'n_service': n_service,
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
    print(f"service_rate mu = {params['service_rate']:.6f} per min")
    for p, lam in enumerate(params['arrival_rate']):
        print(f'period {p:2d}: lambda = {lam:.6f} per min')
