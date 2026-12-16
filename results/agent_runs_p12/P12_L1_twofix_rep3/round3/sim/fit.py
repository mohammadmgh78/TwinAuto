"""Estimate the input models of the warehouse simulation from a history.jsonl file.

Input models (see the System description, "Input models"):
  - Arrivals: Poisson process with one constant rate per half-hour period p (p = 0..15).
    lambda_p = (number of recorded arrivals in period p) / (number of recorded periods p * 30 min).
  - Order size: empirical distribution, relative frequency of each observed size, pooled.
  - Picking time (servers 1 and 2): lognormal; mu and sigma are the mean and standard
    deviation (maximum-likelihood, ddof = 0) of log(pick time), over all recorded pick times.
  - Packing time (server 3): lognormal; pack_mu and pack_sigma are the mean and standard
    deviation (ddof = 0) of log(pack time), over all recorded pack times.
"""
import json
import math
import os
import sys
from collections import Counter

import numpy as np

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    arrivals_in_period = [0] * N_PERIODS
    periods_seen = [0] * N_PERIODS
    size_counts = Counter()
    log_pick_times = []
    log_pack_times = []

    for rec in _read_history(data_dir):
        p = int(rec["period"])
        periods_seen[p] += 1
        for a in rec["arrivals"]:
            arrivals_in_period[p] += 1
            size_counts[a["size"]] += 1
        for st in rec["starts"]:
            server = int(st["server"])
            service = float(st["service"])
            if server in (1, 2):
                log_pick_times.append(math.log(service))
            elif server == 3:
                log_pack_times.append(math.log(service))

    arrival_rates = []
    for p in range(N_PERIODS):
        if periods_seen[p] > 0:
            arrival_rates.append(float(arrivals_in_period[p]) / (periods_seen[p] * PERIOD_MINUTES))
        else:
            arrival_rates.append(0.0)

    total_sizes = sum(size_counts.values())
    size_values = sorted(size_counts)
    size_probs = [float(size_counts[v]) / total_sizes for v in size_values]

    log_arr = np.asarray(log_pick_times, dtype=float)
    pick_mu = float(np.mean(log_arr))
    pick_sigma = float(np.std(log_arr))

    log_pack_arr = np.asarray(log_pack_times, dtype=float)
    pack_mu = float(np.mean(log_pack_arr))
    pack_sigma = float(np.std(log_pack_arr))

    return {
        "arrival_rates": arrival_rates,          # arrivals per minute, periods 0..15
        "size_values": [int(v) if float(v).is_integer() else float(v) for v in size_values],
        "size_probs": size_probs,
        "pick_mu": pick_mu,                      # mean of log pick time (minutes)
        "pick_sigma": pick_sigma,                # std of log pick time
        "pack_mu": pack_mu,                      # mean of log pack time (minutes)
        "pack_sigma": pack_sigma,                # std of log pack time
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    out_path = os.path.join(here, "params.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("wrote", out_path)
    print(json.dumps(params, indent=2))
