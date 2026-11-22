"""Input-parameter uncertainty for subtrace-conditional validation.

E0 showed that with correct logic but input models fitted on finite data, the subtrace tests
reject about 12% of the time at nominal 5%: the fitted parameters differ from the truth, and the
test is powerful enough to notice.

1. Day bootstrap ensemble: resample the repair days with replacement and refit the input models
   on each resample. Replications cycle through the ensemble members, so every member appears
   in every period.
2. Calibrated null: every period shares the same fitted parameters, so their estimation error
   shifts all PIT values together. The PIT values are then dependent, and the i.i.d.-uniform
   null for W1 is too narrow. Each null draw instead picks one ensemble member as a stand-in
   "truth", takes one of its replications in each period as a pseudo-observation, and computes
   that value's PIT against the other replications of the period. By the bootstrap principle,
   the spread of refits around the fit mimics the spread of the fit around the truth.
   This needs no extra simulation.
"""
import numpy as np

from engine import stats


def day_bootstrap_models(records, fit_fn, B, rng):
    """records: repair-period records with a 'day' key. fit_fn(records) -> model dict."""
    days = sorted({r['day'] for r in records})
    by_day = {d: [r for r in records if r['day'] == d] for d in days}
    models = []
    for _ in range(B):
        pick = rng.choice(days, size=len(days), replace=True)
        models.append(fit_fn([r for d in pick for r in by_day[d]]))
    return models


def calibrated_null(reps, member, n_null, rng):
    """Null distribution of W1 accounting for shared parameter error.

    reps: (T, R) replications of one output; member: (T, R) ensemble index of each replication.
    Returns an array of n_null W1 values."""
    T, R = reps.shape
    B = member.max() + 1
    # indices of each member's replications in each period
    idx = [[np.flatnonzero(member[t] == b) for b in range(B)] for t in range(T)]
    out = np.empty(n_null)
    for i in range(n_null):
        b = rng.integers(B)
        u = np.empty(T)
        for t in range(T):
            cand = idx[t][b]
            j = cand[rng.integers(len(cand))] if len(cand) else rng.integers(R)
            # compare only with other members' replications: the true parameters are not
            # part of the ensemble, so the stand-in truth must not be either
            others = reps[t][member[t] != member[t, j]]
            u[t] = stats.randomized_pit(others[None, :], np.array([reps[t, j]]), rng)[0]
        out[i] = stats.w1_uniform(u)
    return out
