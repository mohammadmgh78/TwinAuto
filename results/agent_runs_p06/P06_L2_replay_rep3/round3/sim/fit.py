"""Estimate the input models of the call-centre simulator from history.jsonl.

Input models (from the System description, Input models 1 and 2):
  * Premium and Standard arrivals: independent Poisson processes, piecewise
    constant over the 16 half-hour periods. MLE rate for type X in period k is
    (number of type-X arrivals in period k over all days) / (number of days * 30).
  * Service requirements: lognormal, i.e. ln(S) ~ Normal(m, s), one common (m, s).
    MLE: m = mean of ln(S), s = standard deviation of ln(S) with divisor n
    (no location shift), pooled over all periods and all days.

Only history.jsonl is used (arrival times and service requirements, which are
recorded inputs). events.csv is not read.
"""

import json
import os
import sys

import numpy as np

PERIOD_MINUTES = 30.0
N_PERIODS = 16


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    Return a JSON-serializable dict of parameters."""
    path = os.path.join(data_dir, "history.jsonl")

    n_arr_p = np.zeros(N_PERIODS)
    n_arr_s = np.zeros(N_PERIODS)
    days = set()
    log_service = []

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            k = int(rec["period"])
            days.add(rec["day"])
            n_arr_p[k] += len(rec["arrivals_premium"])
            n_arr_s[k] += len(rec["arrivals_standard"])
            for x in rec["service"]:
                x = float(x)
                if x <= 0:
                    raise ValueError("non-positive service requirement in %s" % path)
                log_service.append(np.log(x))

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no periods found in %s" % path)
    if len(log_service) == 0:
        raise ValueError("no service requirements found in %s" % path)

    observation_time = n_days * PERIOD_MINUTES  # minutes per period, summed over days
    rate_p = n_arr_p / observation_time
    rate_s = n_arr_s / observation_time

    ls = np.asarray(log_service, dtype=float)
    m = float(ls.mean())            # MLE of the lognormal location
    s = float(ls.std(ddof=0))       # MLE of the lognormal scale (divisor n)

    return {
        "period_minutes": PERIOD_MINUTES,
        "n_periods": N_PERIODS,
        "n_days": int(n_days),
        "rate_P": [float(x) for x in rate_p],   # arrivals per minute, period k = index
        "rate_S": [float(x) for x in rate_s],
        "m": m,                                 # mean of ln(service requirement)
        "s": s,                                 # sd of ln(service requirement), divisor n
        "n_service": int(len(ls)),
    }


def _main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out)
    print(json.dumps({k: v for k, v in params.items() if k not in ("rate_P", "rate_S")}, indent=2))


if __name__ == "__main__":
    _main(sys.argv)
