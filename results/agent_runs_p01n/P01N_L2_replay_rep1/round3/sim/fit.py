"""Estimate the input models of the help-desk simulator from history data.

Input models (from the System description, *Input models*):
  * Arrivals: Poisson with one rate lambda_p per period index p (0-15), the
    maximum-likelihood rate  (arrivals incl. balked) / (30 min * history periods with index p).
  * Service requirements: gamma with shape k and scale theta (minutes), the same for
    both servers and all periods, location fixed at 0, fitted by maximum likelihood
    to all `service` values in the history.

Gamma MLE (location 0): with s = ln(mean(x)) - mean(ln x),
    k solves  ln(k) - digamma(k) = s   (unique root, found by brentq),
    theta = mean(x) / k.

Usage:
    python sim/fit.py [data_dir]      # writes sim/params.json
"""

import json
import math
import os
import sys
from pathlib import Path

from scipy.optimize import brentq
from scipy.special import digamma

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _gamma_mle(n, sum_x, sum_log_x):
    """MLE of gamma shape k and scale theta with location 0 from sufficient statistics."""
    if n < 2:
        return None, None
    mean = sum_x / n
    s = math.log(mean) - sum_log_x / n
    if s <= 0.0:  # all values equal: degenerate, no finite MLE
        return None, None
    h = lambda k: math.log(k) - digamma(k) - s   # decreasing in k, root is the MLE
    lo, hi = 1e-6, 1.0
    while h(hi) > 0.0:
        hi *= 2.0
    k = brentq(h, lo, hi, xtol=1e-12, rtol=1e-12, maxiter=500)
    return k, mean / k


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    history = Path(data_dir) / "history.jsonl"

    n_periods = [0] * N_PERIODS      # history periods with each index
    n_arrivals = [0] * N_PERIODS     # arrivals (balked included) per index
    n_service = 0                    # number of service values
    sum_service = 0.0                # sum of service values (minutes)
    sum_log_service = 0.0            # sum of log service values

    with open(history, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            p = int(rec["period"])
            if not 0 <= p < N_PERIODS:
                raise ValueError(f"period index out of range: {p}")
            n_periods[p] += 1
            n_arrivals[p] += len(rec.get("arrivals") or [])
            for s in rec.get("service") or []:
                x = float(s)
                if x <= 0.0:
                    raise ValueError(f"non-positive service value {x}: gamma MLE needs x > 0")
                n_service += 1
                sum_service += x
                sum_log_service += math.log(x)

    # Poisson MLE per period index; None if the index never occurs in the data.
    arrival_rates = [
        (n_arrivals[p] / (PERIOD_MINUTES * n_periods[p])) if n_periods[p] > 0 else None
        for p in range(N_PERIODS)
    ]
    # Gamma MLE (location 0) for service requirements.
    shape, scale = _gamma_mle(n_service, sum_service, sum_log_service)

    return {
        "arrival_rates": arrival_rates,          # lambda_p, arrivals per minute, p = 0..15
        "service_shape": shape,                  # gamma shape k
        "service_scale": scale,                  # gamma scale theta, minutes (mean = k*theta)
        "period_minutes": PERIOD_MINUTES,
        "history_periods_per_index": n_periods,  # for transparency of the estimates
        "arrivals_per_index": n_arrivals,
        "service_count": n_service,
        "service_total_minutes": sum_service,
    }


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    data_dir = sys.argv[1] if len(sys.argv) > 1 else str(here.parent / "data")
    params = fit(data_dir)
    out = os.path.join(str(here), "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps({k: params[k] for k in ("arrival_rates", "service_shape", "service_scale")},
                     indent=2))
    print("wrote", out)
