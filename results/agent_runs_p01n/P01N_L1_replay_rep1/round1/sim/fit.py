"""Parameter estimation for the help-desk simulation model.

Implements the *Input models* section of the System description:

* Arrivals: one Poisson rate per half-hour period,
      lambda_p = (total arrivals in period p over all days, incl. balkers)
                 / (number of days x 30)
* Service requirements: lognormal with location zero, S = exp(mu + sigma Z),
  mu and sigma fitted by maximum likelihood (mean and standard deviation of
  the logarithms of all service requirements, all periods, both servers).

Only ``history.jsonl`` is used. ``events.csv`` is not read.
"""
import json
import os
import sys

import numpy as np

N_PERIODS = 16
PERIOD_LENGTH = 30.0  # minutes


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)
    if not rows:
        raise ValueError("history.jsonl contains no rows")

    days = {int(r["day"]) for r in rows}
    n_days = len(days)

    arrivals_per_period = np.zeros(N_PERIODS, dtype=float)
    services = []
    for r in rows:
        p = int(r["period"])
        if not 0 <= p < N_PERIODS:
            raise ValueError(f"period out of range: {p}")
        # Balking customers are included in "arrivals" by definition.
        arrivals_per_period[p] += len(r["arrivals"])
        services.extend(float(s) for s in r["service"])

    lam = arrivals_per_period / (n_days * PERIOD_LENGTH)  # per minute

    services = np.asarray(services, dtype=float)
    if services.size == 0:
        raise ValueError("no service requirements found")
    if np.any(services <= 0):
        raise ValueError("service requirements must be positive for a lognormal fit")
    logs = np.log(services)
    mu = float(np.mean(logs))            # MLE of mu
    sigma = float(np.std(logs, ddof=0))  # MLE of sigma

    return {
        "lambda": [float(x) for x in lam],   # arrival rate per minute, periods 0..15
        "mu": mu,
        "sigma": sigma,
        "n_days": int(n_days),
        "n_arrivals_by_period": [int(x) for x in arrivals_per_period],
        "n_service": int(services.size),
    }


def _default_data_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(os.path.dirname(here), "data")


if __name__ == "__main__":
    data_dir = sys.argv[1] if len(sys.argv) > 1 else _default_data_dir()
    params = fit(data_dir)
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
