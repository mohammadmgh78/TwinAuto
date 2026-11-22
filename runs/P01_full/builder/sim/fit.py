"""Input-model fitting for the help desk simulator.

Input models (from the System description):
  * Arrivals: Poisson process, one constant rate per half-hour period (16 rates).
    rate[p] = (# recorded arrivals in period p over all days, balks included)
              / (# days observed for period p * 30 minutes)
  * Service: i.i.d. lognormal (no shift), one distribution for both servers and all
    periods.  MLE: mu = mean(log s), sigma = sqrt(mean((log s - mu)^2)).
"""
import json
import math
import os

N_PERIODS = 16
PERIOD_LEN = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, "history.jsonl")
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    counts = [0] * N_PERIODS
    days_obs = [0] * N_PERIODS
    log_s = []
    for r in rows:
        p = int(r["period"])
        counts[p] += len(r.get("arrivals") or [])
        days_obs[p] += 1  # each record is one observed 30-min period
        for s in r.get("service") or []:
            s = float(s)
            if s > 0:
                log_s.append(math.log(s))

    rates = []
    for p in range(N_PERIODS):
        expo = days_obs[p] * PERIOD_LEN
        rates.append(counts[p] / expo if expo > 0 else 0.0)

    n = len(log_s)
    if n == 0:
        raise ValueError("no service times found")
    mu = sum(log_s) / n
    sigma = math.sqrt(sum((x - mu) ** 2 for x in log_s) / n)  # MLE (ddof=0)

    return {
        "arrival_rate": rates,               # per minute, index = period 0..15
        "arrival_counts": counts,
        "days_observed": days_obs,
        "service_lognormal": {"mu": mu, "sigma": sigma, "n": n},
        "capacity": 8,
        "s2_threshold": 5,
        "period_length": PERIOD_LEN,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(os.path.dirname(here), "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
