import json
import os
import numpy as np

N_PERIODS = 16
PERIOD_LEN = 30.0


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).

    - Arrivals: Poisson process per class with a constant rate in each half-hour
      period (rate = mean count over days / 30 min).
    - Service: lognormal, same for both classes, fitted by maximum likelihood
      on all recorded service durations.
    """
    path = os.path.join(data_dir, "history.jsonl")
    counts = {"P": [[] for _ in range(N_PERIODS)], "S": [[] for _ in range(N_PERIODS)]}
    services = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            p = int(r["period"])
            counts["P"][p].append(len(r.get("arrivals_premium") or []))
            counts["S"][p].append(len(r.get("arrivals_standard") or []))
            services.extend(float(x) for x in (r.get("service") or []))
    rates = {}
    for c in ("P", "S"):
        rates[c] = [float(np.mean(v)) / PERIOD_LEN if v else 0.0 for v in counts[c]]
    s = np.asarray([x for x in services if x > 0], dtype=float)
    logs = np.log(s)
    mu = float(np.mean(logs))
    sigma = float(np.std(logs))  # MLE
    return {
        "rate_premium": rates["P"],
        "rate_standard": rates["S"],
        "service_mu": mu,
        "service_sigma": sigma,
        "service_mean": float(np.exp(mu + sigma ** 2 / 2)),
        "n_service": int(len(s)),
    }


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    params = fit(os.path.join(here, "..", "data"))
    with open(os.path.join(here, "params.json"), "w") as f:
        json.dump(params, f, indent=2)
    print(json.dumps(params, indent=2))
