"""Run a candidate simulator under subtrace configurations.

The engine, not the candidate, decides which input streams are fixed to history. When a stream
is simulated, the engine strips the corresponding historical information from what it passes
in (e.g. full service requirements of jobs already in service), so the candidate cannot use it.

Configurations are bit tuples over input processes, here (arrivals, service):
1 = fixed to the historical subtrace, 0 = simulated from the fitted model.
Service is recorded per agent: the requirements of the calls each agent started, in order.
"""
import importlib.util
import itertools
from pathlib import Path

import numpy as np

from .today import copy_state

INPUTS = ('arrivals', 'service')
N_OUT = 4


def load_candidate(path):
    """Import a candidate simulator module from a file path."""
    path = Path(path).resolve()
    spec = importlib.util.spec_from_file_location(f'candidate_{abs(hash(str(path)))}', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, 'simulate_period'):
        raise AttributeError(f'{path} has no simulate_period()')
    return mod


def all_configs(n_inputs=len(INPUTS)):
    return list(itertools.product([0, 1], repeat=n_inputs))


def label(bits, inputs=INPUTS):
    return ', '.join(f"{name}={'hist' if b else 'sim'}" for name, b in zip(inputs, bits))


def _inputs_for(record, bits, inputs=INPUTS):
    state = copy_state(record['state'])
    fixed = {name: ((({k: list(v) for k, v in record[name].items()} if isinstance(record[name], dict)
                      else list(record[name]))) if b else None) for name, b in zip(inputs, bits)}
    if fixed.get('service') is None:
        for srv in state['servers']:
            if srv is not None:
                srv['total'] = None
    return state, fixed


def run_config(candidate, records, bits, R, model, rng, inputs=INPUTS):
    """Returns dict(reps: (T, R, N_OUT) outputs, member, fallback)."""
    T = len(records)
    reps = np.empty((T, R, N_OUT))
    member = np.zeros((T, R), dtype=int)
    fallback = 0
    ensemble = model if isinstance(model, list) else None
    for t, rec in enumerate(records):
        for r in range(R):
            state, fixed = _inputs_for(rec, bits, inputs)
            if ensemble:
                member[t, r] = r % len(ensemble)
                m = ensemble[member[t, r]]
            else:
                m = model
            out = candidate.simulate_period(state, rec['period'], fixed, m, rng)
            reps[t, r] = out['y']
            fallback += out.get('n_fallback', 0)
    return {'reps': reps, 'member': member, 'fallback': fallback}
