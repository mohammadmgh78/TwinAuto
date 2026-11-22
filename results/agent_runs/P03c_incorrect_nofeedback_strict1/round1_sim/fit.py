"""Estimate input models (arrival rates per period/class, lognormal service) from history."""
import json
import os

import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    path = os.path.join(data_dir, "history.jsonl")
    counts = {"P": np.zeros(N_PERIODS), "S": np.zeros(N_PERIODS)}
    n_obs = np.zeros(N_PERIODS)
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            p = int(r["period"])
            n_obs[p] += 1
            counts["P"][p] += len(r.get("arrivals_premium") or [])
            counts["S"][p] += len(r.get("arrivals_standard") or [])
            services.extend(float(x) for x in (r.get("service") or []) if x is not None and x > 0)
    n_obs = np.maximum(n_obs, 1)
    # Poisson arrivals, piecewise-constant rate per half-hour period (per minute)
    rate_p = (counts["P"] / n_obs / PERIOD_LEN).tolist()
    rate_s = (counts["S"] / n_obs / PERIOD_LEN).tolist()
    # Lognormal MLE, same for both classes
    logs = np.log(np.asarray(services))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=0))
    return {
        "period_length": PERIOD_LEN,
        "rate_premium": rate_p,
        "rate_standard": rate_s,
        "service_mu": mu,
        "service_sigma": sigma,
        "service_mean": float(np.exp(mu + sigma ** 2 / 2)),
        "n_service_obs": int(len(services)),
        "cutoff": 3.0,
        "n_agents": 3,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
