"""Final evaluation of an agent-built simulator (run by us, never shown to agents).

1. Subtrace-conditional validation on the held-out days 16-30.
2. Full replay on days 16-30: share of periods reproduced exactly.
3. Probes with hand-built states whose answers are known from the true system.
   P01: overflow rule (Server 2 idle with 1-2 waiting, starts with 3); capacity 8.
   P02: aging (a Standard customer who waited >= 5 min goes before a waiting Premium; one who
        waited 3 min does not); service-time variability (true CV 0.5, exponential would be 1).

Usage: python -I engine/env_evaluate.py --problem P02 --folder C:/TwinAutoRuns/P02_correct_feedback_run1
"""
import argparse
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import runner  # noqa: E402
from engine.env_validate import (OUT_ROOT, load_agent_sim, to_markdown, to_markdown_joint, validate,  # noqa: E402
                                 validate_joint, validate_joint_multi, validate_multi)  # noqa: E402
from engine.problems import PROBLEMS  # noqa: E402


def probes_p01(cand):
    rng = np.random.default_rng(0)
    LONG = {'arr': -2.0, 'elapsed': 0.5, 'total': 100.0}

    def run(queue, servers, arrivals):
        state = {'queue': list(queue), 'servers': [dict(s) if s else None for s in servers]}
        return cand.raw.simulate_period(state, 5, {'arrivals': list(arrivals), 'service': [100.0] * 20}, rng)

    res = {}
    for n in (1, 2, 3):
        res[f's2_busy_with_{n}_waiting'] = float(run([-1.0 - i for i in range(n - 1)], [LONG, None], [1.0])['y'][1])
    res['overflow_rule_ok'] = (res['s2_busy_with_1_waiting'] == 0 and res['s2_busy_with_2_waiting'] == 0
                               and res['s2_busy_with_3_waiting'] > 0)
    for n_wait in (6, 5):
        res[f'balks_with_{n_wait + 2}_in_system'] = int(run([-1.0 - i for i in range(n_wait)], [LONG, LONG], [1.0]).get('n_balk', -1))
    res['capacity_ok'] = res['balks_with_8_in_system'] == 1 and res['balks_with_7_in_system'] == 0
    return res


def probes_p02(cand):
    rng = np.random.default_rng(0)
    LONG = {'arr': -2.0, 'cls': 'P', 'elapsed': 0.5, 'total': 100.0}
    NONE_ARR = {'arrivals_premium': [], 'arrivals_standard': []}

    def aging_case(standard_arr):
        # Agent 1 frees at t = 1; agents 2-3 stay busy. Waiting: a Standard (arrived standard_arr)
        # and a Premium (arrived -1). Correct rule: Standard goes first iff it waited >= 5 min at t = 1.
        state = {'queue': [{'arr': standard_arr, 'cls': 'S'}, {'arr': -1.0, 'cls': 'P'}],
                 'servers': [{'arr': -1.5, 'cls': 'P', 'elapsed': 0.0, 'total': 1.0}, dict(LONG), dict(LONG)]}
        out = cand.raw.simulate_period(state, 5, dict(NONE_ARR, service=[100.0] * 10), rng)
        y1, y2 = out['y']
        nan = lambda v: v is None or (isinstance(v, float) and math.isnan(v))  # noqa: E731
        return 'S' if (nan(y1) and not nan(y2)) else ('P' if (nan(y2) and not nan(y1)) else 'unclear')

    res = {'first_served_when_S_waited_7': aging_case(-6.0),
           'first_served_when_S_waited_3': aging_case(-2.0)}
    res['aging_rule_ok'] = res['first_served_when_S_waited_7'] == 'S' and res['first_served_when_S_waited_3'] == 'P'
    # service variability: one Premium waits for Agent 1, whose fresh job has a simulated duration
    draws = []
    for _ in range(3000):
        state = {'queue': [{'arr': 0.0, 'cls': 'P'}],
                 'servers': [{'arr': 0.0, 'cls': 'S', 'elapsed': 0.0, 'total': None}, dict(LONG), dict(LONG)]}
        y1 = cand.raw.simulate_period(state, 5, dict(NONE_ARR, service=None), rng)['y'][0]
        if y1 is not None and not math.isnan(y1):
            draws.append(y1)
    d = np.array(draws)
    res['service_mean'] = round(float(d.mean()), 3)
    res['service_cv'] = round(float(d.std() / d.mean()), 3)
    res['service_ok'] = abs(res['service_cv'] - 0.5) < 0.1
    return res


def probes_p03(cand, n=400):
    """True rule: Standard promoted iff wait >= max(1, theta - 0.5 * n_standard_waiting), theta ~ U(3, 7)
    per day. Expected share of promotions: (w=8, alone) 1.0; (w=2, alone) 0.0; (w=4.5, 6 Standard
    waiting) 1.0; (w=4.5, alone) 0.5. A fixed 5-min cut-off gives 1, 0, 0, 0; strict priority 0, 0, 0, 0."""
    rng = np.random.default_rng(0)
    LONG = {'arr': -2.0, 'cls': 'P', 'elapsed': 0.5, 'total': 100.0}
    nan = lambda v: v is None or (isinstance(v, float) and math.isnan(v))  # noqa: E731

    def share_standard_first(wait, n_extra):
        hits = 0
        for _ in range(n):
            queue = [{'arr': 1.0 - wait, 'cls': 'S'}] + [{'arr': -0.5, 'cls': 'S'}] * n_extra + [{'arr': -1.0, 'cls': 'P'}]
            state = {'queue': [dict(c) for c in queue],
                     'servers': [{'arr': -1.5, 'cls': 'P', 'elapsed': 0.0, 'total': 1.0}, dict(LONG), dict(LONG)]}
            out = cand.raw.simulate_period(state, 5, {'arrivals_premium': [], 'arrivals_standard': [],
                                                      'service': [100.0] * 10}, rng)
            hits += nan(out['y'][0]) and not nan(out['y'][1])
        return round(hits / n, 3)

    res = {'promoted_wait8_alone': share_standard_first(8.0, 0),
           'promoted_wait2_alone': share_standard_first(2.0, 0),
           'promoted_wait4.5_with_6_standard': share_standard_first(4.5, 5),
           'promoted_wait4.5_alone': share_standard_first(4.5, 0)}
    res['rule_ok'] = (res['promoted_wait8_alone'] >= 0.95 and res['promoted_wait2_alone'] <= 0.05
                      and res['promoted_wait4.5_with_6_standard'] >= 0.95
                      and 0.4 <= res['promoted_wait4.5_alone'] <= 0.6)
    svc = probes_p02(cand)
    res.update({k: svc[k] for k in ('service_mean', 'service_cv', 'service_ok')})
    return res


def probes_p03b(cand, n=400):
    """True rule: Standard promoted iff its wait >= theta_day, theta_day ~ U(3, 7), no queue effect.
    Expected promotion shares: wait 8 -> 1.0; wait 2 -> 0.0; wait 4.5 -> 0.375 (alone and with
    6 Standard waiting); wait 6 -> 0.75. A fixed 3-min cutoff gives 1, 0, 1, 1, 1."""
    rng = np.random.default_rng(0)
    LONG = {'arr': -2.0, 'cls': 'P', 'elapsed': 0.5, 'total': 100.0}
    nan = lambda v: v is None or (isinstance(v, float) and math.isnan(v))  # noqa: E731

    def share(wait, n_extra):
        hits = 0
        for _ in range(n):
            queue = [{'arr': 1.0 - wait, 'cls': 'S'}] + [{'arr': -0.5, 'cls': 'S'}] * n_extra + [{'arr': -1.0, 'cls': 'P'}]
            state = {'queue': [dict(c) for c in queue],
                     'servers': [{'arr': -1.5, 'cls': 'P', 'elapsed': 0.0, 'total': 1.0}, dict(LONG), dict(LONG)]}
            out = cand.raw.simulate_period(state, 5, {'arrivals_premium': [], 'arrivals_standard': [],
                                                      'service': [100.0] * 10}, rng)
            hits += nan(out['y'][0]) and not nan(out['y'][1])
        return round(hits / n, 3)

    res = {'promoted_wait8': share(8.0, 0), 'promoted_wait2': share(2.0, 0),
           'promoted_wait4.5_alone': share(4.5, 0), 'promoted_wait4.5_with_6_standard': share(4.5, 5),
           'promoted_wait6': share(6.0, 0)}
    expected = {'promoted_wait8': 1.0, 'promoted_wait2': 0.0, 'promoted_wait4.5_alone': 0.375,
                'promoted_wait4.5_with_6_standard': 0.375, 'promoted_wait6': 0.75}
    res['max_abs_error'] = round(max(abs(res[k] - v) for k, v in expected.items()), 3)
    res['rule_ok'] = res['max_abs_error'] <= 0.1
    svc = probes_p02(cand)
    res.update({k: svc[k] for k in ('service_mean', 'service_cv', 'service_ok')})
    return res


def replay_match(cand, problem):
    P = PROBLEMS[problem]
    with open(P['data'], 'rb') as f:
        recs = pickle.load(f)['certify']
    y_rep, _ = runner.replay(cand, recs, None, np.random.default_rng(1), P['inputs'])
    y = np.array([r['y'] for r in recs], dtype=float)
    same = np.isclose(y, y_rep, atol=1e-6, equal_nan=True).all(axis=1)
    return {'replay_exact_share': round(float(same.mean()), 3),
            'replay_mean_abs_diff_y1': round(float(np.nanmean(np.abs(y[:, 0] - y_rep[:, 0]))), 4),
            'replay_mean_abs_diff_y2': round(float(np.nanmean(np.abs(y[:, 1] - y_rep[:, 1]))), 4)}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--problem', default='P01', choices=list(PROBLEMS))
    ap.add_argument('--folder', required=True)
    ap.add_argument('--tag', default='final_eval')
    ap.add_argument('--seeds', type=int, default=1)
    ap.add_argument('--joint', action='store_true')
    a = ap.parse_args()
    out = OUT_ROOT / Path(a.folder).name
    out.mkdir(parents=True, exist_ok=True)
    cand = load_agent_sim(a.folder)
    probes = {'P01': probes_p01, 'P02': probes_p02, 'P03': probes_p03, 'P03b': probes_p03b,
              'P03c': probes_p03b, 'P04': lambda c: {}, 'P05': lambda c: {}}[a.problem](cand)
    res = {'probes': probes,  # full replay is not run (not part of the validation)
           'heldout': ((validate_joint_multi(a.folder, a.problem, 'certify', n_seeds=a.seeds) if a.seeds > 1
                        else validate_joint(a.folder, a.problem, 'certify')) if a.joint else
                       (validate_multi(a.folder, a.problem, 'certify', n_seeds=a.seeds) if a.seeds > 1
                        else validate(a.folder, a.problem, 'certify')))}
    (out / f'{a.tag}.json').write_text(json.dumps(res, indent=1), encoding='utf8')
    print(json.dumps({'probes': res['probes']}, indent=1))
    print((to_markdown_joint if a.joint else to_markdown)(res['heldout']))


if __name__ == '__main__':
    main()
