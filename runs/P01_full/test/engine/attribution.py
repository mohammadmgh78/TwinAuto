"""Misalignment attribution (extended paper, Sections 3.2-3.3).

Dataset: one row per (configuration, bootstrap draw) with binary factors
  z_s = 1 if input process s is fixed to its historical subtrace, 0 if simulated,
  z_logic = 0 for the candidate's logic, 1 for the (hypothetical) real-world logic,
and response W = W1 distance between the pooled PIT values and U(0,1).
The anchor row (all inputs historical, real-world logic) has W = 0 by construction.
Bootstrapping resamples each period's R replications, so finite-R noise enters the data
without new simulation. A regression tree's importance scores then apportion the variation
in W across the factors; a linear model with two-way interactions is reported alongside.
"""
import numpy as np
from sklearn.tree import DecisionTreeRegressor

from engine import stats


def bootstrap_w(reps, y, B, rng):
    """reps: (T, R) replications of one output; y: (T,). Returns B bootstrapped W1 values."""
    reps, y = stats._clean(reps), stats._clean(y)
    T, R = reps.shape
    out = np.empty(B)
    rows = np.arange(T)[:, None]
    for b in range(B):
        rb = reps[rows, rng.integers(0, R, size=(T, R))]
        u = stats.randomized_pit(rb, y, rng)
        out[b] = stats.w1_uniform(u)
    return out


def build_dataset(w_by_config, B, include_logic=True):
    """w_by_config: {bits: array of B bootstrapped W}. Returns X (n, S[+1]), W (n,)."""
    X, W = [], []
    for bits, ws in w_by_config.items():
        row = list(bits) + ([0] if include_logic else [])
        X.extend([row] * len(ws))
        W.extend(ws)
    if include_logic:
        S = len(next(iter(w_by_config)))
        X.extend([[1] * (S + 1)] * B)
        W.extend([0.0] * B)
    return np.array(X, float), np.array(W, float)


def tree_importance(X, W, names, seed=0, max_depth=4, min_samples_leaf=20):
    tree = DecisionTreeRegressor(max_depth=max_depth, min_samples_leaf=min_samples_leaf,
                                 random_state=seed).fit(X, W)
    resid = W - tree.predict(X)
    n_leaves = tree.get_n_leaves()
    return {'importance': dict(zip(names, tree.feature_importances_.round(4).tolist())),
            'sim_error_rss_per_df': float((resid ** 2).sum() / (len(W) - n_leaves))}


def linear_effects(X, W, names):
    """Main effects and two-way interactions by least squares (inference, not prediction)."""
    cols, labels = [np.ones(len(W))], ['Intercept']
    S = X.shape[1]
    for s in range(S):
        cols.append(X[:, s]); labels.append(names[s])
    for s in range(S):
        for t in range(s + 1, S):
            cols.append(X[:, s] * X[:, t]); labels.append(f'{names[s]}*{names[t]}')
    A = np.column_stack(cols)
    beta, *_ = np.linalg.lstsq(A, W, rcond=None)
    rank = np.linalg.matrix_rank(A)
    return {'coef': dict(zip(labels, np.round(beta, 4).tolist())),
            'note': None if rank == A.shape[1] else f'design rank {rank} < {A.shape[1]} terms: some effects aliased'}
