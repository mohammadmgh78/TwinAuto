"""Joint bivariate subtrace-conditional test (port of the user's NRL notebook,
external/Subtrace_Conditional/NRL Final/NRL_logic_and_input_error_experiment_bivariate.ipynb).

Per period t and configuration A, the R paired replications (Y1^r, Y2^r) define a bivariate
Gaussian KDE (scipy gaussian_kde, Silverman bandwidth, full covariance H). The Rosenblatt PIT of
the observed pair, ordering (Y1, Y2), is in closed form:
    U1 = mean_r Phi((y1 - Y1^r) / h1)                         (marginal cdf of Y1)
    U2 = sum_r w_r(y1) Phi((y2 - m_r(y1)) / s)                (cdf of Y2 given Y1 = y1)
Under a correct model (U1, U2) ~ Uniform([0,1]^2). The statistic is the W2 distance between the
T pooled pairs and a fixed T-point Halton reference, by exact bipartite matching (Hungarian).

Null: KDE PITs are not exactly uniform, so the null is calibrated from the model's own
replications. Without parameter uncertainty: leave-one-out PIT pairs (as in the notebook).
With an ensemble of refits: each replication's PIT is computed against the replications of the
OTHER ensemble members, and a null draw uses one member as the stand-in truth (same idea as
engine/uncertainty.calibrated_null).

Deviations from the notebook, both for robustness only:
  * undefined outputs (NaN, e.g. no Premium served in a period) become one atom at -1;
  * when the 2x2 KDE covariance is singular (e.g. one output constant across replications),
    a diagonal covariance with per-axis Silverman bandwidths (floor 1e-6) is used, so the other
    coordinate keeps its information. The notebook falls back to a tiny isotropic covariance.
"""
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.special import ndtr
from scipy.stats import gaussian_kde, qmc

from engine.stats import _clean

_REF = {}
_FLOOR = 1e-6


def reference(T, seed=2026):
    if T not in _REF:
        _REF[T] = qmc.Halton(d=2, seed=seed).random(T)
    return _REF[T]


def w2_joint(U):
    """W2 distance between the (T, 2) PIT pairs and the fixed T-point Halton reference."""
    ref = reference(len(U))
    cost = ((U[:, None, :] - ref[None, :, :]) ** 2).sum(axis=2)
    r, c = linear_sum_assignment(cost)
    return float(np.sqrt(cost[r, c].mean()))


def _silverman_1d(x):
    n = len(x)
    s = np.std(x, ddof=1) if n > 1 else 0.0
    return (s * (n * (2 + 2) / 4.0) ** (-1.0 / (2 + 4))) ** 2  # Silverman factor for d = 2


def kde_cov(b1, b2):
    try:
        H = gaussian_kde(np.vstack([b1, b2]), bw_method='silverman').covariance
        if not np.all(np.isfinite(H)) or H[0, 0] <= 0 or H[1, 1] <= 0 or np.linalg.det(H) <= 0:
            raise np.linalg.LinAlgError
        return H
    except (np.linalg.LinAlgError, ValueError):
        return np.diag([max(_silverman_1d(b1), _FLOOR ** 2), max(_silverman_1d(b2), _FLOOR ** 2)])


def _norm_pdf(z):
    return np.exp(-0.5 * z * z)


def pit_against(b1, b2, p1, p2, exclude_self=False):
    """Rosenblatt PIT of points (p1, p2) against the KDE of basis (b1, b2).
    exclude_self: points ARE the basis, each is left out of its own basis (leave-one-out)."""
    H = kde_cov(b1, b2)
    h1 = np.sqrt(H[0, 0])
    beta = H[0, 1] / H[0, 0]
    s = np.sqrt(max(H[1, 1] - H[0, 1] ** 2 / H[0, 0], _FLOOR ** 2))
    d1 = (p1[:, None] - b1[None, :]) / h1
    C1 = ndtr(d1)
    K = _norm_pdf(d1)
    if exclude_self:
        np.fill_diagonal(C1, np.nan)
        np.fill_diagonal(K, 0.0)
        u1 = np.nanmean(C1, axis=1)
    else:
        u1 = C1.mean(axis=1)
    ks = K.sum(axis=1, keepdims=True)
    bad = ~(ks > 0)
    Wt = np.where(bad, 1.0 / K.shape[1], K / np.where(bad, 1.0, ks))
    if exclude_self and bad.any():
        np.fill_diagonal(Wt, 0.0)
        Wt /= Wt.sum(axis=1, keepdims=True)
    m = b2[None, :] + beta * (p1[:, None] - b1[None, :])
    u2 = (Wt * ndtr((p2[:, None] - m) / s)).sum(axis=1)
    return np.column_stack([u1, u2])


def pit_pairs(reps, y):
    """reps: (T, R, 2), y: (T, 2) -> (T, 2) observed PIT pairs."""
    reps, y = _clean(reps), _clean(y)
    return np.vstack([pit_against(reps[t, :, 0], reps[t, :, 1], y[t, :1], y[t, 1:])
                      for t in range(len(y))])


def null_pool(reps, member=None):
    """(T, R, 2) PIT pairs of each replication under H0 (model = truth).
    member None: leave-one-out. Otherwise against the other ensemble members' replications."""
    reps = _clean(reps)
    T, R, _ = reps.shape
    pool = np.empty((T, R, 2))
    for t in range(T):
        a, b = reps[t, :, 0], reps[t, :, 1]
        if member is None:
            pool[t] = pit_against(a, b, a, b, exclude_self=True)
            continue
        for k in np.unique(member[t]):
            mine = member[t] == k
            pool[t, mine] = pit_against(a[~mine], b[~mine], a[mine], b[mine])
    return pool


def null_w2(pool, n, rng, member=None):
    """Monte Carlo null of W2. With members, each draw uses one member as the stand-in truth."""
    T, R, _ = pool.shape
    out = np.empty(n)
    rows = np.arange(T)
    for i in range(n):
        if member is None:
            j = rng.integers(0, R, size=T)
        else:
            k = rng.integers(member.max() + 1)
            j = np.array([rng.choice(np.flatnonzero(member[t] == k)) for t in rows])
        out[i] = w2_joint(pool[rows, j])
    return out


def bootstrap_w2(reps, y, B, rng):
    """Resample each period's R replication pairs (same index for both outputs), recompute W2."""
    reps = _clean(reps)
    T, R, _ = reps.shape
    out = np.empty(B)
    rows = np.arange(T)[:, None]
    for b in range(B):
        out[b] = w2_joint(pit_pairs(reps[rows, rng.integers(0, R, size=(T, R))], y))
    return out
