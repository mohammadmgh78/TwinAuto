"""Statistics for subtrace-conditional validation (univariate version).

Follows the extended paper (WSC2026_Trace_Driven_Validation.pdf), Sections 2.2-2.3, with two
choices made for TwinAuto:

* Randomized rank PIT: U = (#{reps < y} + V * (#{reps == y} + 1)) / (R + 1), V ~ U(0,1).
  If y and the R replications are exchangeable (correct model), U is exactly U(0,1) for any R,
  including outputs with point masses (e.g. Server 2 idle all period). This gives an exact null,
  so no correct-model replications are needed to calibrate it.
* W1 to U(0,1) computed exactly by the quantile coupling (the paper's midpoint formula is the
  first-order version of the same integral).
"""
from functools import lru_cache

import numpy as np

NAN_SENTINEL = -1.0  # outputs that are undefined (e.g. no departures) are treated as one low atom


def _clean(x):
    x = np.asarray(x, dtype=float)
    return np.where(np.isnan(x), NAN_SENTINEL, x)


def randomized_pit(reps, y, rng):
    """reps: (T, R) replications, y: (T,) observations -> (T,) PIT values."""
    reps, y = _clean(reps), _clean(y)
    below = (reps < y[:, None]).sum(axis=1)
    ties = (reps == y[:, None]).sum(axis=1)
    v = rng.random(len(y))
    return (below + v * (ties + 1)) / (reps.shape[1] + 1)


def w1_uniform(u):
    """Exact Wasserstein-1 distance between the empirical law of u and U(0,1)."""
    x = np.sort(np.asarray(u, dtype=float))
    T = len(x)
    a = np.arange(T) / T
    b = a + 1.0 / T
    mid = (a + b) / 2
    inside = ((x - a) ** 2 + (b - x) ** 2) / 2
    left = (mid - x) / T
    right = (x - mid) / T
    return float(np.where(x <= a, left, np.where(x >= b, right, inside)).sum())


@lru_cache(maxsize=64)
def null_w1(T, n_mc=5000, seed=12345):
    """Monte Carlo null distribution of W1 for T i.i.d. U(0,1) values (exact under H0)."""
    rng = np.random.default_rng(seed + T)
    return np.array([w1_uniform(rng.random(T)) for _ in range(n_mc)])


def pvalue(w, T, n_mc=5000):
    null = null_w1(T, n_mc)
    return (1 + np.sum(null >= w)) / (1 + len(null))


def holm(pvals):
    """Holm step-down adjusted p-values (FWER), as in the extended paper Section 2.3."""
    p = np.asarray(pvals, dtype=float)
    m = len(p)
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for k, i in enumerate(order):
        running = max(running, (m - k) * p[i])
        adj[i] = min(1.0, running)
    return adj
