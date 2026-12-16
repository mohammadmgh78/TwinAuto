"""Estimate the input models of the clinic simulation from history data.

Input models (from the System description):
  1. Arrivals: Poisson, one rate per 30-minute period (per minute), times a
     daily gamma demand factor with mean 1 and shape k (k fitted to daily totals).
  2. Class: Bernoulli, p = share of urgent patients.
  3. Triage service: lognormal, fitted to all triage service times.
  4. Consultation service: lognormal, fitted to all consultation service times.
"""
import json
import os

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import gammaln

N_PERIODS = 16
PERIOD_MINUTES = 30.0


def _read_history(data_dir):
    path = os.path.join(data_dir, 'history.jsonl')
    rows = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _lognormal_mle(values):
    """MLE of the lognormal parameters: mean and std of the log values."""
    x = np.asarray(values, dtype=float)
    x = x[x > 0]
    lx = np.log(x)
    return {'mu': float(lx.mean()), 'sigma': float(lx.std())}


def _nb_shape_mle(totals, mu):
    """MLE of the shape k of the negative binomial with size k and success
    probability k / (k + mu) (mean mu), fitted to the daily totals."""
    y = np.asarray(totals, dtype=float)
    if mu <= 0 or len(y) == 0:
        return 1e6

    def nll(log_k):
        k = float(np.exp(log_k))
        p = k / (k + mu)
        ll = (gammaln(y + k) - gammaln(k) - gammaln(y + 1.0)
              + k * np.log(p) + y * (np.log(mu) - np.log(k + mu)))
        return -float(ll.sum())

    res = minimize_scalar(nll, bounds=(np.log(1e-3), np.log(1e6)), method='bounded')
    return float(np.exp(res.x))


def fit(data_dir) -> dict:
    """Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters."""
    rows = _read_history(data_dir)

    days = {r['day'] for r in rows}
    n_days = len(days)

    arrivals_per_period = np.zeros(N_PERIODS)
    n_arrivals = 0
    n_urgent = 0
    triage_times = []
    consult_times = []
    for r in rows:
        p = int(r['period'])
        arr = r.get('arrivals', [])
        arrivals_per_period[p] += len(arr)
        for a in arr:
            n_arrivals += 1
            if a['cls'] == 'U':
                n_urgent += 1
        for s in r.get('starts', []) or []:
            if int(s['server']) == 1:
                triage_times.append(float(s['service']))
            else:
                consult_times.append(float(s['service']))

    # Rate per minute in each period: arrivals per period divided by total minutes observed.
    arrival_rate = (arrivals_per_period / (n_days * PERIOD_MINUTES)).tolist()

    p_urgent = n_urgent / n_arrivals if n_arrivals > 0 else 0.0

    # Daily totals: sum of len(arrivals) over each day's records.
    day_totals = {}
    for r in rows:
        day_totals[r['day']] = day_totals.get(r['day'], 0) + len(r.get('arrivals', []))
    mu_day = PERIOD_MINUTES * float(sum(arrival_rate))
    k_demand = _nb_shape_mle(list(day_totals.values()), mu_day)

    # Shape j of the period factor F: moment rule (not maximum likelihood).
    # E[d,p] = (T[d] / mu) * 30 * lambda_p; R = sum (n - E)^2 / E / (days*16 - 30);
    # j = (mu / 16) / (R - 1).
    chi2 = 0.0
    for r in rows:
        n_dp = len(r.get('arrivals', []))
        t_d = day_totals[r['day']]
        e_dp = (t_d / mu_day) * PERIOD_MINUTES * float(arrival_rate[int(r['period'])]) if mu_day > 0 else 0.0
        if e_dp > 0:
            chi2 += (n_dp - e_dp) ** 2 / e_dp
    dof = n_days * N_PERIODS - 30
    R_stat = chi2 / dof if dof > 0 else float('nan')
    if R_stat > 1.0:
        j_period = (mu_day / N_PERIODS) / (R_stat - 1.0)
    else:
        # Rule gives no positive shape (R <= 1): no extra period overdispersion.
        j_period = 1e6

    return {
        'arrival_rate': [float(v) for v in arrival_rate],
        'k': float(k_demand),
        'j': float(j_period),
        'p_urgent': float(p_urgent),
        'triage': _lognormal_mle(triage_times),
        'consult': _lognormal_mle(consult_times),
        'n_days': n_days,
    }


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(here, '..', 'data')
    params = fit(data_dir)
    out_path = os.path.join(here, 'params.json')
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(params, f, indent=2)
    print('saved', out_path)
