"""Estimate the input models of the help desk simulation from history.jsonl.

Input models (see CLAUDE.md, System description, *Input models*):
  * Arrivals: piecewise-constant-rate Poisson process with 16 period rates.
      lambda_p = (arrivals in period p over all days, balkers included)
                 / (number of days * 30 minutes)
  * Service: exponential with one rate mu, the MLE 1 / (mean service requirement),
      pooled over both servers and all periods.

Only the `history.jsonl` file is used. The event log is not used.
"""
import json
from pathlib import Path

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    history_path = Path(data_dir) / 'history.jsonl'

    days = set()
    arrival_counts = [0] * N_PERIODS
    service_sum = 0.0
    service_n = 0

    with open(history_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(int(rec['day']))
            p = int(rec['period'])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f'period out of range: {p}')
            # Arrivals include customers who balked (they are arrivals).
            arrival_counts[p] += len(rec.get('arrivals') or [])
            for s in rec.get('service') or []:
                service_sum += float(s)
                service_n += 1

    n_days = len(days)
    if n_days == 0:
        raise ValueError('no days found in history.jsonl')
    if service_n == 0 or service_sum <= 0.0:
        raise ValueError('no positive service requirements found')

    observed_minutes_per_period = n_days * PERIOD_MINUTES
    arrival_rates = [arrival_counts[p] / observed_minutes_per_period
                     for p in range(N_PERIODS)]
    service_rate = service_n / service_sum  # MLE: 1 / mean

    return {
        'arrival_rates': [float(x) for x in arrival_rates],  # customers per minute, p = 0..15
        'service_rate': float(service_rate),                  # customers per minute
        'n_days': int(n_days),
        'n_service_observations': int(service_n),
        'arrival_counts_per_period': [int(c) for c in arrival_counts],
    }


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    params = fit(here.parent / 'data')
    with open(here / 'params.json', 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
