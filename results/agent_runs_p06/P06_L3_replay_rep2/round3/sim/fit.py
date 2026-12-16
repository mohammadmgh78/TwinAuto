"""Estimate the input models of the call-centre simulator.

Input models (from the System description, 'Input models'):
  * Premium arrivals: Poisson, piecewise-constant rate per half-hour period p (0..15).
        lambdaP[p] = (# Premium arrivals in period p over all days) / (n_days * 30)
  * Standard arrivals: same, with lambdaS[p].
  * Service times: lognormal, S = exp(m + s*Z), one pair (m, s) for all types,
        agents and periods. MLE: m = mean of ln(S), s = std of ln(S) (divisor n).

Only data/history.jsonl is used (arrival times and service requirements).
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
    hist_path = os.path.join(data_dir, "history.jsonl")

    days = set()
    count_p = [0] * N_PERIODS
    count_s = [0] * N_PERIODS
    log_service = []

    with open(hist_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            days.add(rec["day"])
            count_p[p] += len(rec.get("arrivals_premium") or [])
            count_s[p] += len(rec.get("arrivals_standard") or [])
            for s in rec.get("service") or []:
                s = float(s)
                if not s > 0.0:
                    raise ValueError("non-positive service duration: %r" % s)
                log_service.append(math.log(s))

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in " + hist_path)
    exposure = n_days * PERIOD_MINUTES  # observed minutes in each period

    lambda_p = [c / exposure for c in count_p]
    lambda_s = [c / exposure for c in count_s]

    n_service = len(log_service)
    if n_service == 0:
        raise ValueError("no service durations found; cannot fit lognormal (m, s)")
    # MLE of lognormal: mean and standard deviation (divisor n) of log durations.
    m = sum(log_service) / n_service
    s = math.sqrt(sum((x - m) ** 2 for x in log_service) / n_service)

    return {
        "model": {
            "arrivals": "piecewise-constant Poisson, rate per 30-min period",
            "service": "lognormal: ln S ~ Normal(m, s), one pair for all types/agents/periods",
        },
        "period_minutes": PERIOD_MINUTES,
        "n_periods": N_PERIODS,
        "n_days": n_days,
        "lambda_P": lambda_p,
        "lambda_S": lambda_s,
        "counts_P": count_p,
        "counts_S": count_s,
        "m": m,
        "s": s,
        "n_service": n_service,
    }


if __name__ == "__main__":
    # Usage: python fit.py <data_dir>
    # Writes sim/params.json next to this file.
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
