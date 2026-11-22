"""Baseline: the true P03b rule (cutoff theta ~ U(3, 7) drawn per call), with fitted input models."""
import pickle, sys
sys.path.insert(0, r'C:/A&M/ICML/TwinAuto/problems/P03b_callcenter/reference')
import sim as ref
import make_history as mh
with open(r'C:/A&M/ICML/TwinAuto/problems/P03b_callcenter/data/history.pkl', 'rb') as f:
    _P = {k: (v.tolist() if hasattr(v, 'tolist') else v) for k, v in mh.fit_input_models(pickle.load(f)['repair']).items()}
def simulate_period(state, period, fixed, rng, params=None):
    return {'y': ref.simulate_period(state, period, fixed, dict(params or _P), rng)['y']}
