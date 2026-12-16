"""Real P01 experiments behind the figures in extension/results_p01.md.

Every simulator here is written by us (experiments/method_p01_full/harness/faulty_simulator.py) with
one planted fault switched on by a config. No agent is involved. For each simulator:
  - step replay on days 1-15 (engine: experiments/method_p01_full/token_replay.py)
  - subtrace-conditional tests with importance (the P01_full test engine, run_test.validate)

Run from the TwinAuto folder:
  python -I extension/p01_experiments.py models            # build the simulator folders
  python -I extension/p01_experiments.py replay            # step replay for every model (fast)
  python -I extension/p01_experiments.py subtrace [names]  # subtrace tests (slow, about 1-2 min each)
Results go to extension/p01_results/<name>.json.
"""
import importlib.util
import json
import pickle
import shutil
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT / 'experiments' / 'method_p01_full' / 'harness'
MODELS = ROOT / 'extension' / 'p01_runs'
RESULTS = ROOT / 'extension' / 'p01_results'
TEST = ROOT / 'runs' / 'P01_full' / 'test'
BUILDER_DATA = ROOT / 'runs' / 'P01_full' / 'builder' / 'data'

# planted faults: name -> (class, config, description)
SUITE = {
    'correct':      ('none', {}, 'true logic, correct input models'),
    'L1_cap7':      ('L1', {'capacity': 7}, 'balks at 7 in system instead of 8'),
    'L1_waiting':   ('L1', {'count_waiting': True}, 'capacity counts waiting customers only'),
    'L2_lifo':      ('L2', {'lifo': True}, 'both servers take the last customer in the queue'),
    'L2_s2lifo':    ('L2', {'s2_lifo': True}, 'Server 2 takes the last customer in the queue'),
    'L3_minwait2':  ('L3', {'s1_min_wait': 2}, 'Server 1 starts only with 2 or more waiting'),
    'L3_nojoin':    ('L3', {'s1_no_join': True}, 'Server 1 is not checked when a customer joins'),
    'L4_thr5':      ('L4', {'threshold': 5}, 'Server 2 threshold 5 instead of 3'),
    'L4_thr2':      ('L4', {'threshold': 2}, 'Server 2 threshold 2 instead of 3'),
    'T_s2slow':     ('timing', {'s2_slow': 1.3}, 'service on Server 2 takes 30% longer'),
    'T_elapsed':    ('timing', {'ignore_elapsed': True}, 'elapsed service ignored at a hot start'),
    'B_drop':       ('bookkeeping', {'drop_on_s2': True}, 'a waiting customer is lost when Server 2 starts'),
    'B_balkq':      ('bookkeeping', {'balk_to_queue': True}, 'a balking customer still joins the queue'),
    # input-model faults (F6)
    'I_svc':        ('input', {'service_scale': 1.25}, 'correct logic, service model 25% too long'),
    'I_svc_thr5':   ('input+L4', {'service_scale': 1.25, 'threshold': 5}, 'service model 25% too long and threshold 5'),
    # compensation (F2): threshold 5 with arrival rates x1.15 and service x0.8 (found by grid search)
    'C_thr5_comp':  ('L4+input', {'threshold': 5, 'rate_scale': 1.15, 'service_scale': 0.8},
                     'threshold 5, arrivals x1.15, service x0.8'),
    # stacked errors: level 1 is L4_thr5; each level adds one error
    'S2_stack':     ('L4+L2', {'threshold': 5, 's2_lifo': True}, 'level 2: threshold 5, Server 2 takes the last'),
    'S3_stack':     ('L4+L2+L1', {'threshold': 5, 's2_lifo': True, 'capacity': 7}, 'level 3: level 2 + capacity 7'),
    'S4_stack':     ('L4+L2+L1+input', {'threshold': 5, 's2_lifo': True, 'capacity': 7, 'exp_service': True},
                     'level 4: level 3 + exponential service'),
    # what is left after the threshold is repaired, and after all logic is repaired
    'S3_left':      ('L2+L1', {'s2_lifo': True, 'capacity': 7}, 'level 3 with the threshold repaired'),
    'S4_left':      ('input', {'exp_service': True}, 'level 4 with all logic repaired'),
    # second set of stacked cases: threshold 5; + wrong service distribution; + capacity 6
    'L1_cap6':      ('L1', {'capacity': 6}, 'balks at 6 in system instead of 8'),
    'I_uni':        ('input', {'uni_service': True}, 'uniform service between min and max'),
    'N2_exp':       ('L4+input', {'threshold': 5, 'exp_service': True}, 'case 2 with exponential service'),
    'N2_uni':       ('L4+input', {'threshold': 5, 'uni_service': True}, 'case 2 with uniform service'),
    'N3_exp':       ('L4+L1+input', {'threshold': 5, 'exp_service': True, 'capacity': 6}, 'case 3, exponential'),
    # random decision (F9): Server 2 starts with probability 0.7 whenever 2 or more wait
    'R_s2random':   ('L4 random', {'threshold': 2, 's2_random': 0.7}, 'Server 2 starts with prob. 0.7 when 2+ wait'),
}


def run_decision_pit(names, R=30):
    """Per-decision randomized PIT for Server 2 (L4): at every real decision point where Server 2 is
    free, hot-start the model R times and estimate P(start). Order: idle < start."""
    tr = load('tr', ROOT / 'experiments' / 'method_p01_full' / 'token_replay.py')
    recs = data()['repair']
    for name in names:
        sim = load(f'sim_{name}', MODELS / name / 'sim' / 'simulator.py')
        rng = np.random.default_rng(7)
        pits, p_start, w_seen = [], [], []
        for rec in recs:
            real = tr.RealState(rec)
            steps = tr.group_steps(rec['log'])
            for k, (t, entries) in enumerate(steps):
                t_next = steps[k + 1][0] if k + 1 < len(steps) else tr.PERIOD_LEN
                st = real.to_candidate(t)
                fixed = {'arrivals': list(real.arrivals), 'service': real.service[real.svc_ptr:]}
                idle2 = real.servers[1] is None
                r_adm, r_start, _ = tr.decisions(entries, 0)
                w = len(real.queue) + sum(v == 'admit' for v in r_adm.values()) - (r_start[0] is not None)
                free2 = idle2 or any(e[1] == 'depart' and e[3] == 1 for e in entries)
                for e in entries:
                    real.apply(*e)
                if not free2:
                    continue
                starts = 0
                for _ in range(R):
                    o = sim.simulate_period(json.loads(json.dumps(st)), rec['period'], fixed, rng,
                                            t_start=t, t_stop=max(t + 5e-7, t_next - 1e-6), record=True)
                    starts += any(abs(ev[0] - t) < 1e-6 and ev[1] == 'start' and ev[3] == 2 for ev in o['events'])
                p = starts / R
                d = r_start[1] is not None
                v = rng.random()
                pits.append(((1 - p) + v * p) if d else v * (1 - p))
                p_start.append(p)
                w_seen.append(int(w))
        u = np.sort(np.array(pits))
        n = len(u)
        w1 = float(np.mean(np.abs(u - (2 * np.arange(1, n + 1) - 1) / (2 * n))))
        null = [float(np.mean(np.abs(np.sort(rng.random(n)) - (2 * np.arange(1, n + 1) - 1) / (2 * n))))
                for _ in range(500)]
        save(name, 'decision_pit', {'pits': pits, 'p_start': p_start, 'w_seen': w_seen, 'W': w1,
                                    'null_q95': float(np.quantile(null, 0.95)), 'n': n, 'R': R})
        print(name, 'decisions', n, 'W', round(w1, 4), 'null95', round(float(np.quantile(null, 0.95)), 4))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_model(name, cfg):
    sim = MODELS / name / 'sim'
    if sim.exists():
        shutil.rmtree(sim)
    sim.mkdir(parents=True)
    shutil.copy(HARNESS / 'faulty_simulator.py', sim / 'simulator.py')
    shutil.copy(HARNESS / 'faulty_fit.py', sim / 'fit.py')
    (sim / 'config.json').write_text(json.dumps(cfg))
    fit = load(f'fit_{name}', sim / 'fit.py')
    (sim / 'params.json').write_text(json.dumps(fit.fit(BUILDER_DATA)))


def data():
    with open(TEST / 'data' / 'history.pkl', 'rb') as f:
        return pickle.load(f)


def save(name, key, value):
    RESULTS.mkdir(exist_ok=True)
    p = RESULTS / f'{name}.json'
    d = json.loads(p.read_text()) if p.exists() else {}
    d[key] = value
    p.write_text(json.dumps(d, indent=1, default=str))


def run_replay(names):
    tr = load('tr', ROOT / 'experiments' / 'method_p01_full' / 'token_replay.py')
    recs = data()['repair']
    for name in names:
        sim = load(f'sim_{name}', MODELS / name / 'sim' / 'simulator.py')
        summ, steps = tr.replay(sim.simulate_period, recs)
        per_day, per_period = {}, {}
        for s in steps:
            for c in set(s['blame']):
                per_day.setdefault(c, {}).setdefault(str(s['day']), 0)
                per_day[c][str(s['day'])] += 1
                gp = (s['day'] - 1) * 16 + s['period']   # global period index, 0..239
                per_period.setdefault(c, {}).setdefault(str(gp), 0)
                per_period[c][str(gp)] += 1
        save(name, 'replay', {'summary': summ, 'mismatches_by_day': per_day, 'mismatches_by_period': per_period})
        print(name, {c: v[1] for c, v in summ['counts'].items() if v[1]})


def run_subtrace(names, R=50, B=50):
    sys.path.insert(0, str(TEST))
    rt = load('run_test_mod', TEST / 'run_test.py')
    d = data()
    for name in names:
        res = rt.validate(MODELS / name, d, 'repair', R, B, 2026)
        save(name, 'subtrace', res)
        print(name, [(r['config'], r['output'], r['W'], r['null_q95'], r['p_holm']) for r in res['rows']],
              res['importance'])


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd, names = sys.argv[1], sys.argv[2:] or list(SUITE)
    if cmd == 'models':
        for n in names:
            build_model(n, SUITE[n][1])
        print('built', len(names), 'models in', MODELS)
    elif cmd == 'replay':
        run_replay(names)
    elif cmd == 'subtrace':
        run_subtrace(names)
    elif cmd == 'decision_pit':
        run_decision_pit(names)
