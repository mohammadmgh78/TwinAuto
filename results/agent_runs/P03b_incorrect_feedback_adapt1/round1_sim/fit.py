"""Fit input models: per-period Poisson arrival rates per class, lognormal service."""
import json
import os
import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    path = os.path.join(data_dir, "history.jsonl")
    cnt_p = np.zeros(N_PERIODS)
    cnt_s = np.zeros(N_PERIODS)
    n_obs = np.zeros(N_PERIODS)
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            k = int(r["period"])
            cnt_p[k] += len(r.get("arrivals_premium") or [])
            cnt_s[k] += len(r.get("arrivals_standard") or [])
            n_obs[k] += 1
            services.extend(float(x) for x in (r.get("service") or []) if x is not None and x > 0)
    n_obs = np.maximum(n_obs, 1)
    rate_p = (cnt_p / n_obs / PERIOD_LEN).tolist()
    rate_s = (cnt_s / n_obs / PERIOD_LEN).tolist()
    logs = np.log(np.asarray(services))
    mu = float(logs.mean())
    sigma = float(logs.std(ddof=1))
    return {
        "rate_premium": rate_p,   # arrivals per minute, per period
        "rate_standard": rate_s,
        "service_mu": mu,         # lognormal parameters of service time (minutes)
        "service_sigma": sigma,
        "cutoff": 3.0,
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    p = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(p, f, indent=2)
    print(json.dumps(p, indent=2))
