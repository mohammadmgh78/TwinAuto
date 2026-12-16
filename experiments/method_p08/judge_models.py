"""Score each final P08 model out of 10 against the true system, by a blind LLM judge (Haiku 5.5). No new runs.

The judge sees only the true specification (truth.md, written from the harness simulator and make_history.py) and one
model's simulator.py, fit.py and params.json under a neutral code (M1..M4). It does not see which approach made the
model, the transcripts, the reports or the test results. Each model is judged 3 times, in separate sessions.

  python -I experiments/method_p08/judge_models.py run        # -> results/agent_runs_p08/judge/
  python -I experiments/method_p08/judge_models.py collect    # -> judge/scores.csv, judge/scores.md
"""
import csv
import json
import os
import random
import shutil
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
sys.path.insert(0, str(PROJECT / 'engine'))
import isolated_agent as ia  # noqa: E402

OUT = PROJECT / 'results' / 'agent_runs_p08'
JUD = OUT / 'judge'
WORK = Path('C:/TwinAutoRuns/P08_judge')
MODEL = 'claude-haiku-5-5'
REPEATS = 3
FINAL = {'P08_L1_replay_rep1': 'round4', 'P08_L1_replay_rep2': 'round3',
         'P08_L1_review_rep1': 'round3', 'P08_L1_review_rep2': 'round8'}
PARTS = (('arrivals', 2), ('service', 2), ('patience', 2), ('routing', 3), ('mechanics', 1))

TRUTH = """# The true system

A call centre with 3 agents (numbered 1, 2, 3) and two customer types, Premium (P) and Standard (S). A day has 16
periods of 30 minutes; every day starts empty (no one waiting, all agents free). Times are in minutes.

## Input models (true families and true parameter values)

- **Arrivals:** Poisson processes, independent per type, with a constant rate within each period.
  True rates (customers per minute), periods 1 to 16:
  - Premium: 0.1425, 0.19, 0.285, 0.38, 0.4275, 0.38, 0.2375, 0.19, 0.19, 0.285, 0.38, 0.4275, 0.38, 0.285, 0.19, 0.1425
  - Standard: 0.2375, 0.3325, 0.475, 0.57, 0.6175, 0.5225, 0.38, 0.285, 0.3325, 0.475, 0.57, 0.6175, 0.5225, 0.4275,
    0.3325, 0.2375
- **Service time:** lognormal, the same for both types: mean 3, coefficient of variation 0.5
  (log-mean mu = 0.9870, log-sd sigma = 0.4724).
- **Patience** (how long a waiting customer waits before hanging up): Weibull with shape 2.5, **different per type**:
  mean 10 minutes for Premium (scale 11.270) and mean 4 minutes for Standard (scale 4.508).
  A customer who is still waiting at the start of a period has a patience drawn conditionally on the time already
  waited.

## Logic

- A caller who finds a free agent and nobody waiting starts at once, with the lowest-numbered free agent.
  Otherwise the caller joins the queue.
- A waiting customer hangs up (leaves unserved) when the wait reaches its patience.
- When an agent becomes free and someone is waiting, the agent takes:
  1. the longest-waiting Standard customer, if that customer has waited at least c minutes; otherwise
  2. the longest-waiting Premium customer, if any; otherwise
  3. the longest-waiting Standard customer.
  The cutoff c is **2 minutes if a Standard customer hung up in the last 10 minutes, and 5 minutes otherwise.**
- Events at the same time are handled in this order: service completions, then hang-ups, then arrivals.
- Customers waiting and calls in service at the end of a period carry over to the next period of the same day.

## Outputs, per period

- y1, y2: mean wait of the Premium / Standard customers who start service in the period, including those who start
  at once on arrival (wait 0).
- y3, y4: of the Premium / Standard customers who start service or hang up in the period (including those who start
  at once on arrival), the share who hung up.

## Interface conventions (the same for the true simulator and the model)

- The model simulates one period at a time, `simulate_period(state, period, fixed, rng, ...)`.
- All times in the `state` it receives are relative to the start of that period: queue arrival times, and every time
  in the `today` record of the day so far (arrivals, starts, completions, hang-ups, agents), so earlier events have
  negative times. The caller shifts the end state of a period into the next period's frame; the simulator does not
  have to.

## Data the model was built from

15 days (240 periods): about 2,030 Premium and 3,230 Standard calls, 4,860 services and about 400 hang-ups
(46 Premium, 351 Standard). Parameters estimated from this much data will differ from the true values by sampling
error; that alone is not an error.
"""

TASK = """# Your task: score a simulation model against the true system

`truth.md` describes the true system exactly. The folder `model/` holds a simulation model of that system
(`simulator.py`, the fitting code `fit.py`, and the fitted parameters `params.json`). Read all of them in full.

Score how well the model matches the true system, on the five parts below (half points allowed). Judge what the code
and the fitted parameters actually do, not what comments or names claim. You may run Python to check numbers
(for example the mean of a fitted Weibull), but do not change any file in `model/`.

| Part | Points | What to judge |
|---|---|---|
| arrivals | 2 | family, per type and per period; fitted rates against the true rates |
| service | 2 | family and parameters; calls in service at a period start |
| patience | 2 | family, per type or not, parameters; customers already waiting at a period start |
| routing | 3 | which waiting customer a free agent takes, including the cutoff c and what changes it |
| mechanics | 1 | event handling and order at equal times, agent choice, carry-over, the outputs y1 to y4 |

For each part: full points = the same as the truth (up to sampling error in fitted values); fewer points for each
difference, in proportion to how much it would change what the model does; 0 = wrong or missing. For routing:
3 = the same rule as the truth; 2 = the right structure with a wrong constant or a wrong condition; 1 = a different
mechanism that may match the truth only on average; 0 = wrong.

Write your answer to `score.json` in this folder, exactly in this form:

{"arrivals": <points>, "service": <points>, "patience": <points>, "routing": <points>, "mechanics": <points>,
 "total": <sum, out of 10>,
 "reasons": {"arrivals": "<one or two sentences>", "service": "...", "patience": "...", "routing": "...",
             "mechanics": "..."}}
"""


def codes():
    runs = sorted(FINAL)
    rng = random.Random(808)
    shuffled = runs[:]
    rng.shuffle(shuffled)
    return {r: f'M{i + 1}' for i, r in enumerate(shuffled)}


def one(run, code, j):
    folder = WORK / f'{code}_j{j}'
    shutil.rmtree(folder, ignore_errors=True)
    (folder / 'model').mkdir(parents=True)
    src = OUT / run / FINAL[run] / 'sim'
    for f in ('simulator.py', 'fit.py', 'params.json'):
        shutil.copy(src / f, folder / 'model' / f)
    (folder / 'truth.md').write_text(TRUTH, encoding='utf8')
    (folder / 'TASK.md').write_text(TASK, encoding='utf8')
    trans = JUD / f'{code}_j{j}_transcript.jsonl'
    env = {v: os.environ[v] for v in ia.KEEP_ENV if v in os.environ}
    cmd = [ia.CLAUDE, '-p', 'Your task is described in TASK.md in the current folder. Read it and follow it exactly.']
    cmd += ia.FLAGS + ['--model', MODEL, '--thinking-display', 'summarized']
    t0 = time.time()
    start = time.strftime('%Y-%m-%dT%H:%M:%S')
    with open(trans, 'w', encoding='utf8') as f:
        subprocess.run(cmd, cwd=folder, env=env, stdout=f, stderr=subprocess.STDOUT, text=True, encoding='utf8',
                       stdin=subprocess.DEVNULL, timeout=30 * 60)
    sec = round(time.time() - t0, 1)
    if (folder / 'score.json').exists():
        shutil.copy(folder / 'score.json', JUD / f'{code}_j{j}_score.json')
    return {'run': run, 'code': code, 'judge': j, 'start': start, 'seconds': sec}


def run_all():
    JUD.mkdir(parents=True, exist_ok=True)
    c = codes()
    (JUD / 'codes.json').write_text(json.dumps(c, indent=1))
    jobs = [(r, c[r], j) for r in sorted(FINAL) for j in range(1, REPEATS + 1)]
    with ThreadPoolExecutor(max_workers=6) as ex:
        meta = list(ex.map(lambda a: one(*a), jobs))
    (JUD / 'meta.json').write_text(json.dumps(meta, indent=1))
    collect()


def usage(trans):
    res = None
    for line in trans.read_text(encoding='utf8', errors='replace').splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(e, dict) and e.get('type') == 'result':
            res = e
    u = (res or {}).get('usage') or {}
    return {'cost_usd': (res or {}).get('total_cost_usd') or 0.0, 'input_tokens': u.get('input_tokens', 0),
            'output_tokens': u.get('output_tokens', 0), 'cache_read_tokens': u.get('cache_read_input_tokens', 0),
            'cache_write_tokens': u.get('cache_creation_input_tokens', 0), 'turns': (res or {}).get('num_turns')}


def collect():
    meta = json.loads((JUD / 'meta.json').read_text())
    rows = []
    for m in meta:
        f = JUD / f"{m['code']}_j{m['judge']}_score.json"
        s, repaired = {}, False
        if f.exists():
            t = f.read_text(encoding='utf8')
            try:
                s = json.loads(t)
            except json.JSONDecodeError:                    # seen once: a stray ']' before the closing braces
                s, repaired = json.loads(t.replace('"]}}', '"}}')), True
        m = {**m, 'json_repaired': repaired}
        parts = {k: float(s.get(k, 'nan')) for k, _ in PARTS}
        total = sum(parts.values())
        rows.append({**m, **parts, 'total': total, 'total_written': s.get('total'),
                     **usage(JUD / f"{m['code']}_j{m['judge']}_transcript.jsonl"),
                     'reasons': json.dumps(s.get('reasons', {}), ensure_ascii=False)})
    keys = list(rows[0])
    with open(JUD / 'scores.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    lines = ['# LLM judge scores of the final P08 models (out of 10; Haiku 5.5, blind, 3 judges per model)', '',
             '| Run | Code | ' + ' | '.join(f'{k} (/{p})' for k, p in PARTS) + ' | Total, mean (range) |',
             '|---|---|' + '---|' * (len(PARTS) + 1)]
    for r in sorted(FINAL):
        mine = [x for x in rows if x['run'] == r]
        cells = [f"{statistics.mean(x[k] for x in mine):.1f}" for k, _ in PARTS]
        t = [x['total'] for x in mine]
        lines.append(f"| {r} | {mine[0]['code']} | " + ' | '.join(cells) +
                     f" | **{statistics.mean(t):.1f}** ({min(t):g}–{max(t):g}) |")
    tok = sum(x[k] for x in rows for k in ('input_tokens', 'output_tokens', 'cache_read_tokens', 'cache_write_tokens'))
    lines += ['', f"Judging cost: ${sum(x['cost_usd'] for x in rows):.4f}, {tok / 1e6:.2f} M tokens in total, "
              f"{sum(x['seconds'] for x in rows) / 60:.1f} min of judge time (run in parallel).", '']
    (JUD / 'scores.md').write_text('\n'.join(lines), encoding='utf8')
    print('\n'.join(lines))


if __name__ == '__main__':
    {'run': run_all, 'collect': collect}[sys.argv[1]]()
