"""Estimate the input models of the call-centre simulator from history.jsonl.

Input models (from the System description, Input models 1-2):
  1. Premium and Standard arrivals: independent piecewise-constant Poisson
     processes, one rate per type per period (16 periods), MLE =
     arrivals / exposure, exposure = number of days * 30 minutes.
  2. Service requirements: exponential with one common rate mu,
     MLE mu = n / sum(requirements).
"""

import json
import os


N_PERIODS = 16
PERIOD_LENGTH = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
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
    records = _read_history(data_dir)

    days = sorted({int(r["day"]) for r in records})
    n_days = len(days)
    if n_days == 0:
        raise ValueError("history.jsonl contains no days")

    n_arr_p = [0] * N_PERIODS
    n_arr_s = [0] * N_PERIODS
    service_sum = 0.0
    service_n = 0

    for r in records:
        p = int(r["period"])
        n_arr_p[p] += len(r.get("arrivals_premium") or [])
        n_arr_s[p] += len(r.get("arrivals_standard") or [])
        svc = r.get("service") or []
        service_n += len(svc)
        service_sum += float(sum(svc))

    exposure = n_days * PERIOD_LENGTH  # minutes observed per period
    lam_p = [n / exposure for n in n_arr_p]
    lam_s = [n / exposure for n in n_arr_s]

    if service_n == 0 or service_sum <= 0:
        raise ValueError("no service requirements found in history.jsonl")
    mu = service_n / service_sum

    return {
        "n_periods": N_PERIODS,
        "period_length": PERIOD_LENGTH,
        "n_days": n_days,
        "lam_p": lam_p,          # arrivals per minute, Premium, by period
        "lam_s": lam_s,          # arrivals per minute, Standard, by period
        "mu": mu,                # service rate per minute (common to all)
        "n_service": service_n,
    }
