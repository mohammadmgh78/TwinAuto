"""Estimate the input models of the help desk simulator from a data folder.

Input models (from the System description):
  1. Arrivals: Poisson, one constant rate (calls per minute) per half-hour period.
     Rate of period p = (number of arrivals in period p over all days) / (number of days * 30).
  2. Service requirements, two lognormal distributions, constant over the day:
     - Agents 1 and 2 share one lognormal, fitted to the calls started by Agents 1 and 2
       over all periods.
     - Agent 3 has his own lognormal, fitted to the calls started by Agent 3 over all periods.
     Parameters = mean and standard deviation (maximum-likelihood, ddof=0) of the
     logarithm of the service requirements.

Only data/history.jsonl is used. Run as a script to save sim/params.json:
    python sim/fit.py [data_dir]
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
    path = os.path.join(data_dir, "history.jsonl")
    days = set()
    arrival_counts = [0] * N_PERIODS
    service_12 = []
    service_3 = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            days.add(row["day"])
            p = int(row["period"])
            arrival_counts[p] += len(row["arrivals"])
            for agent, agent_list in row["service"].items():
                values = [float(s) for s in agent_list]
                if str(agent) == "3":
                    service_3.extend(values)
                else:
                    service_12.extend(values)

    n_days = len(days)
    arrival_rate = [
        arrival_counts[p] / (n_days * PERIOD_MINUTES) if n_days > 0 else 0.0
        for p in range(N_PERIODS)
    ]

    def lognormal_fit(values):
        logs = [math.log(s) for s in values if s > 0.0]
        n = len(logs)
        mu = sum(logs) / n
        sigma = math.sqrt(sum((x - mu) ** 2 for x in logs) / n)
        return mu, sigma, n

    mu12, sigma12, n12 = lognormal_fit(service_12)
    mu3, sigma3, n3 = lognormal_fit(service_3)

    return {
        "period_minutes": PERIOD_MINUTES,
        "n_periods": N_PERIODS,
        "n_days": n_days,
        "arrival_rate": arrival_rate,
        "service_log_mean_agents12": mu12,
        "service_log_sd_agents12": sigma12,
        "n_service_samples_agents12": n12,
        "service_log_mean_agent3": mu3,
        "service_log_sd_agent3": sigma3,
        "n_service_samples_agent3": n3,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "..", "data")
    params = fit(data_dir)
    with open(os.path.join(here, "params.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, indent=2)
    print("saved", os.path.join(here, "params.json"))
