"""Run a candidate simulator under subtrace configurations.

The engine, not the candidate, decides which input streams are fixed to history. When a stream
is simulated, the engine strips the corresponding historical information from what it passes
in (e.g. full service requirements of jobs already in service), so the candidate cannot use it.

Configurations are bit tuples over input processes, here (arrivals, service):
1 = fixed to the historical subtrace, 0 = simulated from the fitted model.
"""
import importlib.util
import itertools
from pathlib import Path

import numpy as np

from .today import copy_state

INPUTS = ('arrivals', 'service')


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
    """inputs: names of the input processes, matching both the record keys and the keys of
    `fixed` in the simulator interface. 'service' is treated specially: when it is simulated,
    the true requirements of jobs already in service are hidden."""
    state = copy_state(record['state'])
    fixed = {name: ((({k: list(v) for k, v in record[name].items()} if isinstance(record[name], dict)
                      else list(record[name]))) if b else None) for name, b in zip(inputs, bits)}
    fixed.setdefault('patience', None)
    for c in state['queue']:
        if fixed.get('patience') is None:
            c.pop('patience', None)
    if fixed.get('service') is None:
        for srv in state['servers']:
            if srv is not None:
                srv['total'] = None
    return state, fixed


def run_config(candidate, records, bits, R, model, rng, inputs=INPUTS):
    """Returns dict(reps: (T, R, 2) outputs, fallback: total fallback draws).

    model: one input-model dict, or a list of them (an ensemble expressing parameter
    uncertainty); with a list, each replication uses a randomly chosen member."""
    T = len(records)
    reps = np.empty((T, R, 4))
    member = np.zeros((T, R), dtype=int)  # which ensemble member produced each replication
    fallback = 0
    ensemble = model if isinstance(model, list) else None
    for t, rec in enumerate(records):
        for r in range(R):
            state, fixed = _inputs_for(rec, bits, inputs)
            if ensemble:
                member[t, r] = r % len(ensemble)  # balanced: every member appears in every period
                m = ensemble[member[t, r]]
            else:
                m = model
            out = candidate.simulate_period(state, rec['period'], fixed, m, rng)
            reps[t, r] = out['y']
            fallback += out.get('n_fallback', 0)
    return {'reps': reps, 'member': member, 'fallback': fallback}


def replay(candidate, records, model, rng, inputs=INPUTS):
    """Full-trace replay (all inputs fixed). Returns outputs (T, 2) and event logs."""
    ys, logs = [], []
    for rec in records:
        state, fixed = _inputs_for(rec, (1,) * len(inputs), inputs)
        out = candidate.simulate_period(state, rec['period'], fixed, model, rng)
        ys.append(out['y'])
        logs.append(out.get('log'))
    return np.array(ys), logs
