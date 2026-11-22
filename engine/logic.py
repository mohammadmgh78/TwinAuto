"""Logic tests.

* Full-trace exceedance test (extended paper, Section 3.1): d_t = y_t - y~_t from full replay;
  the logic is accepted for output k if the share of periods with |d_t,k| > eps_k is <= gamma_k.
* Event-log agreement with the reference (deterministic replay check used in E0).
"""
import numpy as np


def exceedance_test(y_obs, y_replay, eps, gamma):
    y_obs, y_replay = np.asarray(y_obs, float), np.asarray(y_replay, float)
    d = y_obs - y_replay
    both_nan = np.isnan(y_obs) & np.isnan(y_replay)
    d = np.where(both_nan, 0.0, d)
    d = np.where(np.isnan(d), np.inf, d)  # undefined on one side only counts as a miss
    rho = (np.abs(d) > np.asarray(eps)).mean(axis=0)
    return {'rho': rho, 'accept': rho <= np.asarray(gamma), 'max_abs_d': np.abs(d).max(axis=0)}


def logs_match(logs_a, logs_b, tol=1e-9):
    """Share of periods whose event logs agree (same events, same order, times within tol)."""
    same = 0
    for la, lb in zip(logs_a, logs_b):
        if la is None or lb is None or len(la) != len(lb):
            continue
        if all(ea[1:] == eb[1:] and abs(ea[0] - eb[0]) <= tol for ea, eb in zip(la, lb)):
            same += 1
    return same / len(logs_a)
