"""Estimate the input models of the call-centre simulator.

Input models (from the System description, *Input models*):
  1. Arrivals: independent Poisson processes per type (P, S) with a rate that is
     piecewise constant over the 16 half-hour periods and does not depend on the day.
     rate[type][period] = (number of arrivals of that type in that period over all days)
                          / (number of days * 30 minutes).
  2. Service requirements: one lognormal distribution (ln X ~ Normal(mu, sigma)) for all
     customers. mu = mean(ln X), sigma = sd(ln X) with divisor n (maximum likelihood).
"""
import json
import math
import os
import sys


def _read_history(path):
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    history_path = os.path.join(data_dir, "history.jsonl")
    records = _read_history(history_path)

    n_periods = 16
    period_minutes = 30.0
    days = sorted({int(r["day"]) for r in records})
    n_days = len(days)
    if n_days == 0:
        raise ValueError("no days found in " + history_path)

    count_p = [0] * n_periods
    count_s = [0] * n_periods
    service = []
    for r in records:
        k = int(r["period"])
        count_p[k] += len(r.get("arrivals_premium") or [])
        count_s[k] += len(r.get("arrivals_standard") or [])
        service.extend(float(x) for x in (r.get("service") or []))

    observed_time = n_days * period_minutes  # minutes observed per period
    # Rates are per minute.
    rate_p = [c / observed_time for c in count_p]
    rate_s = [c / observed_time for c in count_s]

    n_serv = len(service)
    if n_serv == 0:
        raise ValueError("no service requirements found")
    if any(x <= 0 for x in service):
        raise ValueError("service requirements must be positive for a lognormal fit")
    # Lognormal MLE: ln X ~ Normal(mu, sigma); sigma uses divisor n.
    logs = [math.log(x) for x in service]
    mu = sum(logs) / n_serv
    sigma = math.sqrt(sum((v - mu) ** 2 for v in logs) / n_serv)

    return {
        "n_days": n_days,
        "period_minutes": period_minutes,
        "arrival_rate_premium": rate_p,       # per minute, index = period 0..15
        "arrival_rate_standard": rate_s,      # per minute, index = period 0..15
        "arrival_counts_premium": count_p,
        "arrival_counts_standard": count_s,
        "service_dist": "lognormal",
        "lognormal_mu": mu,                   # mean of ln X
        "lognormal_sigma": sigma,             # sd of ln X (divisor n)
        "service_count": n_serv,
    }


def _main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = argv[1] if len(argv) > 1 else os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    out = os.path.join(here, "params.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out)
    print("lognormal mu =", params["lognormal_mu"], "sigma =", params["lognormal_sigma"],
          "n =", params["service_count"])
    print("n_days =", params["n_days"])


if __name__ == "__main__":
    _main(sys.argv)
