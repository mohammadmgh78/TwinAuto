"""Parameter estimation for the call-centre simulator.

Input models (from the System description, Input models section):
  1. Arrivals: Poisson, 16 piecewise-constant rates per type (P and S).
     rate[type][period] = total arrivals of type in period / (n_days * 30).
  2. Service: lognormal, one (mu, sigma) pair shared by all customers.
     X = exp(mu + sigma * Z), Z ~ N(0, 1).
     MLE: mu = mean(ln x), sigma = sqrt(mean((ln x - mu)^2)) (divisor = number of requirements).
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
N_PERIODS = 16
PERIOD_MINUTES = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    history_path = os.path.join(str(data_dir), "history.jsonl")

    days = set()
    arr_counts = {"P": [0] * N_PERIODS, "S": [0] * N_PERIODS}
    log_service = []

    with open(history_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            days.add(rec["day"])
            p = int(rec["period"])
            if not (0 <= p < N_PERIODS):
                raise ValueError(f"period out of range: {p}")
            arr_counts["P"][p] += len(rec.get("arrivals_premium") or [])
            arr_counts["S"][p] += len(rec.get("arrivals_standard") or [])
            for s in rec.get("service") or []:
                if float(s) <= 0:
                    raise ValueError(f"non-positive service requirement: {s}")
                log_service.append(math.log(float(s)))

    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in history")
    if not log_service:
        raise ValueError("no service requirements found in history")

    exposure = n_days * PERIOD_MINUTES  # minutes of observation per period
    arrival_rate = {
        t: [arr_counts[t][p] / exposure for p in range(N_PERIODS)] for t in ("P", "S")
    }

    # Lognormal maximum-likelihood estimates (divisor = number of requirements).
    n = len(log_service)
    mu = sum(log_service) / n
    sigma = math.sqrt(sum((x - mu) ** 2 for x in log_service) / n)

    return {
        "n_days": n_days,
        "arrival_rate": arrival_rate,   # per minute, per type, per period
        "service_mu": mu,               # mean of ln(service requirement)
        "service_sigma": sigma,         # std dev of ln(service requirement)
        "n_service": n,
    }


def main(argv):
    data_dir = argv[1] if len(argv) > 1 else os.path.join(HERE, "..", "data")
    out_path = argv[2] if len(argv) > 2 else os.path.join(HERE, "params.json")
    params = fit(data_dir)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(params, fh, indent=2)
    print(f"wrote {out_path}")
    print(json.dumps({k: v for k, v in params.items() if k != "arrival_rate"}, indent=2))


if __name__ == "__main__":
    main(sys.argv)
