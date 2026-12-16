"""Run a candidate simulator under subtrace configurations (P10-P12).

Configurations are bit tuples over the inputs (arrivals, service): 1 = fixed to the historical subtrace, 0 = simulated
from the fitted model. When service is simulated the engine removes the full requirements of the jobs already in
service from the state, so the candidate cannot use them.
"""
import numpy as np

from engine import today as td

INPUTS = ('arrivals', 'service')
N_OUT = 4


def inputs_for(record, bits, stations, abandon=False):
    state = td.copy_state(record['state'], stations)
    fixed = {'arrivals': [dict(a) for a in record['arrivals']] if bits[0] else None,
             'service': {k: list(v) for k, v in record['service'].items()} if bits[1] else None}
    if abandon:
        fixed['patience'] = None          # patience is only partly observed: always simulated in these tests
    if not bits[1]:
        for s in state['servers']:
            if s is not None:
                s['total'] = None
    return state, fixed


def run_config(candidate, records, bits, R, rng, stations, abandon=False):
    """R runs of the candidate (with its own fitted parameters) per recorded period; outputs as an array (T, R, 4)."""
    reps = np.empty((len(records), R, N_OUT))
    for t, rec in enumerate(records):
        for r in range(R):
            state, fixed = inputs_for(rec, bits, stations, abandon)
            reps[t, r] = candidate.simulate_period(state, rec['period'], fixed, None, rng)['y']
    return reps
