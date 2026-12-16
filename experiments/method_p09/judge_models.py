"""Score each final P09 model out of 10 against the true system, by a blind LLM judge (Haiku 5.5). No new runs.

The judge sees only the true specification (truth.md, written from the harness simulator and make_history.py) and one
model's simulator.py, fit.py and params.json under a neutral code (M1..M4). It does not see which approach made the
model, the transcripts, the reports or the test results. Each model is judged 3 times, in separate sessions.

  python -I experiments/method_p09/judge_models.py run        # -> results/agent_runs_p09/judge/
  python -I experiments/method_p09/judge_models.py collect    # -> judge/scores.csv, judge/scores.md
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

OUT = PROJECT / 'results' / 'agent_runs_p09'
JUD = OUT / 'judge'
WORK = Path('C:/TwinAutoRuns/P09_judge')
MODEL = 'claude-haiku-5-5'
REPEATS = 3
FINAL = {d.name: sorted((p.name for p in d.glob('round[0-9]*')), key=lambda s: int(s[5:]))[-1]
         for d in sorted(OUT.glob('P09_L1_*_rep*')) if d.is_dir() and any(d.glob('round[0-9]*'))}
PARTS = (('arrivals', 2), ('service', 3), ('agent3', 4), ('mechanics', 1))

TRUTH = """# The true system

An IT help desk with 3 agents (numbered 1, 2, 3) and one queue of callers. A day has 16 periods of 30 minutes; every day
starts empty (no one waiting, no call in service). Times are in minutes. Callers never hang up.

## Input models (true families and true parameter values)

- **Arrivals:** a Poisson process with a constant rate within each period. True rates (callers per minute), periods 1
  to 16: 0.30, 0.40, 0.55, 0.70, 0.75, 0.65, 0.50, 0.40, 0.40, 0.55, 0.70, 0.75, 0.70, 0.55, 0.40, 0.30
- **Service time:** lognormal with coefficient of variation 0.5, **different per agent**: mean 3 minutes for Agents 1
  and 2 (log-mean mu = 0.9870, log-sd sigma = 0.4724) and mean 6 minutes for Agent 3 (mu = 1.6802, sigma = 0.4724).
  A call already in service at the start of a period has its remaining service drawn conditionally on the service
  already received, from the distribution of the agent serving it.

## Logic

- Agents 1 and 2 always answer the phones. Agent 3 does back-office work and is on the phones only:
  - while it serves a call, and
  - **for 10 minutes after it finishes a call** (if no call comes to it in those 10 minutes, it goes back to the back
    office). At the start of a day Agent 3 is in the back office.
- When a call arrives and leaves **4 or more callers waiting**, Agent 3 (if it is not serving a call) joins the phones
  and takes the caller who has waited longest.
- A caller who finds an agent on the phones free and nobody waiting starts at once, with the lowest-numbered free agent
  on the phones (so Agent 3, while it is on the phones, takes a call only if Agents 1 and 2 are both busy). Otherwise
  the caller joins the queue, served first come, first served.
- An agent who finishes a call takes the caller who has waited longest, if anyone is waiting.
- Events at the same time are handled in this order: service completions (Agent 1, 2, 3), then arrivals.
- Callers waiting and calls in service at the end of a period carry over to the next period of the same day.

## Outputs, per period

- y1: mean wait of the calls that start service in the period, including those that start at once (wait 0).
- y2: of those calls, the share started by Agent 3.
- y3: of those calls, the share that waited more than 2 minutes.
- y4: the time-average number of callers waiting (in the queue, not in service) during the period.

## Interface conventions (the same for the true simulator and the model)

- The model simulates one period at a time, `simulate_period(state, period, fixed, rng, ...)`.
- All times in the `state` it receives are relative to the start of that period: queue arrival times, and every time
  in the `today` record of the day so far (arrivals, starts, completions, and each agent's last completion), so earlier
  events have negative times. The caller shifts the end state of a period into the next period's frame; the simulator
  does not have to.
- When service is fixed to history, it is given per agent: the requirements of the calls each agent starts, in order.

## Data the model was built from

15 days (240 periods): about 3,890 calls, of which about 510 were served by Agent 3. Parameters estimated from this
much data will differ from the true values by sampling error; that alone is not an error.
"""

TASK = """# Your task: score a simulation model against the true system

`truth.md` describes the true system exactly. The folder `model/` holds a simulation model of that system
(`simulator.py`, the fitting code `fit.py`, the fitted parameters `params.json`, and any other file it
uses). Read all of them in full.

Score how well the model matches the true system, on the five parts below (half points allowed). Judge what the code
and the fitted parameters actually do, not what comments or names claim. You may run Python to check numbers
(for example the mean of a fitted Weibull), but do not change any file in `model/`.

| Part | Points | What to judge |
|---|---|---|
| arrivals | 2 | family and per-period rates; fitted rates against the true rates |
| service | 3 | family, per agent or not, parameters; calls in service at a period start |
| agent3 | 4 | when Agent 3 is on the phones: when it joins, how long it stays after a call, and what changes it |
| mechanics | 1 | queue discipline, agent choice for arrivals, event order at equal times, carry-over, the outputs y1 to y4 |

For each part: full points = the same as the truth (up to sampling error in fitted values); fewer points for each
difference, in proportion to how much it would change what the model does; 0 = wrong or missing. For agent3:
4 = the same rule as the truth; 3 = the right structure with a wrong constant; 2 = the right structure with a wrong or
missing condition; 1 = a different mechanism that may match the truth only on average; 0 = wrong.

Write your answer to `score.json` in this folder, exactly in this form:

{"arrivals": <points>, "service": <points>, "agent3": <points>, "mechanics": <points>,
 "total": <sum, out of 10>,
 "reasons": {"arrivals": "<one or two sentences>", "service": "...", "agent3": "...", "mechanics": "..."}}
"""


def codes():
    runs = sorted(FINAL)
    rng = random.Random(909)
    shuffled = runs[:]
    rng.shuffle(shuffled)
    return {r: f'M{i + 1}' for i, r in enumerate(shuffled)}


def one(run, code, j):
    folder = WORK / f'{code}_j{j}'
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    shutil.copytree(OUT / run / FINAL[run] / 'sim', folder / 'model', ignore=shutil.ignore_patterns('__pycache__'))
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


def run_new():
    """Judge only the runs that have no scores yet (codes continue after the existing ones); keeps the rest."""
    old = json.loads((JUD / 'codes.json').read_text())
    meta = json.loads((JUD / 'meta.json').read_text())
    new = sorted(r for r in FINAL if r not in old)
    rng = random.Random(910)
    rng.shuffle(new)
    c = {**old, **{r: f'M{len(old) + i + 1}' for i, r in enumerate(new)}}
    (JUD / 'codes.json').write_text(json.dumps(c, indent=1))
    jobs = [(r, c[r], j) for r in new for j in range(1, REPEATS + 1)]
    with ThreadPoolExecutor(max_workers=6) as ex:
        meta += list(ex.map(lambda a: one(*a), jobs))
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
    lines = ['# LLM judge scores of the final P09 models (out of 10; Haiku 5.5, blind, 3 judges per model)', '',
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
    {'run': run_all, 'run_new': run_new, 'collect': collect}[sys.argv[1]]()
