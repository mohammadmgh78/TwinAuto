"""Agent instruction files for P1-P5 (p08b, p09u, p10, p11, p12), written from one template per role (python -I common/texts.py).

  builder_CLAUDE.md     the builder (both arms): directed rebuilds, a fresh session each round
  collector_A.md        the collector of arm A (our framework, directed correction)
  collector_B.md        the collector of arm B (LLM review): the same, with the reviewer's report instead of ours
  reviewer_CLAUDE.md    the LLM reviewer of arm B: logs and outputs only, no code execution
Written to problems/<p>/agents/.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

INFO = {
    'p08b': dict(
        SYSTEM='call centre', JOB='caller', JOBS='callers', ATTR='cls',
        ATTR_DESC="`cls`: `P` (Premium) or `S` (Standard)",
        SERVERS='the three agents (servers 1, 2 and 3)',
        QUEUES="`queue`: the callers waiting for an agent",
        QUEUE_KEYS="'queue': [caller, ...]",
        ROUTE='A caller leaves when the call ends; an arriving caller may balk (leave at once, without joining the queue).',
        OUTPUTS=["`y1`: mean wait (minutes, from the call to the start of service) of the **Premium** callers who "
                 "**start** service in the period (also those who start at once, with wait 0), or NaN if none start",
                 "`y2`: the same, for the **Standard** callers",
                 "`y3`: of the **Premium** callers who call in the period, the share who **balked**, or NaN if none "
                 "call",
                 "`y4`: the same, for the **Standard** callers"],
        REVIEW_CHECK=('which caller is served when and by which agent, how long calls take, which callers balk, '
                      'and the arrivals'),
        CLASSES=True, BALK=True,
    ),
    'p09u': dict(
        SYSTEM='help desk', JOB='caller', JOBS='callers', ATTR=None, ATTR_DESC='',
        SERVERS='the three agents (servers 1, 2 and 3)',
        QUEUES="`queue`: the callers waiting for an agent",
        QUEUE_KEYS="'queue': [caller, ...]",
        ROUTE='A caller leaves when the call ends.',
        OUTPUTS=["`y1`: mean wait (minutes, from the call to the start of service) of the calls that **start** service "
                 "in the period (also those that start at once, with wait 0), or NaN if none start",
                 "`y2`: of the calls that start service in the period, the share started by **Agent 3**, or NaN if "
                 "none start",
                 "`y3`: of the calls that start service in the period, the share that waited **more than 2 "
                 "minutes**, or NaN if none start",
                 "`y4`: the time-average number of callers waiting (not in service) during the period"],
        REVIEW_CHECK=('which caller is served when and by which agent, when Agent 3 answers the phones, how long '
                      'calls take, and the arrivals'),
        CLASSES=False,
    ),
    'p10': dict(CLASSES=True,
        SYSTEM='repair shop', JOB='job', JOBS='jobs', ATTR='type',
        ATTR_DESC="`type`: the job type, `A`, `B` or `C`",
        SERVERS='the three technicians (server 1 = Technician 1, 2 = Technician 2, 3 = Technician 3)',
        QUEUES="`queue`: the jobs waiting for a technician",
        QUEUE_KEYS="'queue': [job, ...]",
        ROUTE='A job leaves the shop when its repair ends.',
        OUTPUTS=["`y1`: mean wait (minutes, arrival to start of repair) of the jobs that **start** repair in the period "
                 "(also those that start at once, with wait 0), or NaN if none start",
                 "`y2`: of the jobs that start repair in the period, the share started by **Technician 3**, or NaN if "
                 "none start",
                 "`y3`: of the jobs that start repair in the period, the share that waited **more than 15 minutes**, "
                 "or NaN if none start",
                 "`y4`: the time-average number of jobs waiting (not in repair) during the period"],
        REVIEW_CHECK='which job is started and when, by which technician, how long repairs take, and the arrivals',
    ),
    'p11': dict(CLASSES=True,
        SYSTEM='clinic', JOB='patient', JOBS='patients', ATTR='cls',
        ATTR_DESC="`cls`: `U` (urgent) or `R` (routine)",
        SERVERS='the triage nurse (server 1) and the two doctors (servers 2 and 3)',
        QUEUES="`triage_queue`: the patients waiting for the nurse; `doctor_queue`: the patients waiting for a doctor",
        QUEUE_KEYS="'triage_queue': [patient, ...], 'doctor_queue': [patient, ...]",
        ROUTE=('A patient whose triage ends joins the doctor queue at that moment (its `q` becomes that time; there is '
               'no separate event); a patient leaves when the consultation ends.'),
        OUTPUTS=["`y1`: mean wait for a doctor (minutes, from joining the doctor queue to the start of the "
                 "consultation) of the patients who **start** a consultation in the period, or NaN if none start",
                 "`y2`: the same, for the **routine** patients only, or NaN if none start",
                 "`y3`: of the patients who start a consultation in the period, the share that waited for a doctor "
                 "**more than 30 minutes**, or NaN if none start",
                 "`y4`: the time-average number of patients waiting for a doctor (in the doctor queue) during the "
                 "period"],
        REVIEW_CHECK=('who is seen and when, by whom, in which order urgent and routine patients are seen, how long '
                      'triage and consultations take, and the arrivals'),
    ),
    'p12': dict(
        SYSTEM='warehouse', JOB='order', JOBS='orders', ATTR='size',
        ATTR_DESC="`size`: the number of items in the order",
        SERVERS='the two pickers (servers 1 and 2) and the packer (server 3)',
        QUEUES="`queue`: the orders waiting to be picked; `pack_queue`: the picked orders waiting for the packer",
        QUEUE_KEYS="'queue': [order, ...], 'pack_queue': [order, ...]",
        ROUTE=('An order whose picking ends joins the pack queue at that moment (its `q` becomes that time; there is '
               'no separate event); an order leaves when its packing ends.'),
        OUTPUTS=["`y1`: mean wait for picking (minutes, arrival to start of picking) of the orders that **start** "
                 "picking in the period, or NaN if none start",
                 "`y2`: mean time from arrival to the end of packing of the orders whose packing **ends** in the "
                 "period, or NaN if none",
                 "`y3`: of the orders that start picking in the period, the share that waited **more than 10 "
                 "minutes**, or NaN if none start",
                 "`y4`: the time-average number of orders waiting to be picked (in `queue`) during the period"],
        REVIEW_CHECK='which order is started and when, by which worker, how long picking and packing take, and the arrivals',
    ),
}

DATA = """- `data/history.jsonl`: one line per 30-minute period (16 periods per day; every day starts empty). Fields:
  - `day`, `period` (0–15)
  - `state`: the system state at the start of the period, in the format of the interface below (with `today`)
  - `arrivals`: the @JOBS@ that arrived in the period, each `{"t": time, "id": id, "@ATTR@": ...}` (@ATTR_DESC@), times in minutes from the period start
  - `service`: `{"1": [...], "2": [...], "3": [...]}`, the service requirements (minutes) of the @JOBS@ each server started in the period, in the order that server started them
  - `starts`: every start of service in the period, in order: `{"t", "server", "id", "wait", "@ATTR@", "service"}` (`wait`: time since the @JOB@ joined that queue; `service`: its service requirement)
  - `y1`, `y2`, `y3`, `y4`: the recorded outputs (defined below)
- `data/events.csv`: the event log, with columns `day, period, time, event, id, server`. Events are `arrive`, `start`, `depart`; `server` is 1, 2 or 3 for `start` and `depart`. @JOBS_CAP@ are numbered 1, 2, 3, … within each day in order of arrival. Servers: @SERVERS@."""

OUTPUTS_HDR = "## Outputs per period\n\n"

INTERFACE = """## Interface (required)

**`sim/fit.py`** must define:

```python
def fit(data_dir) -> dict:
    \"\"\"Estimate the input models from the files in data_dir (same format as data/).
    Return a JSON-serializable dict of parameters.\"\"\"
```

It must work on any folder with this format, not only `data/`. Save the parameters for your own data in `sim/params.json`.

**`sim/simulator.py`** must define:

```python
def simulate_period(state, period, fixed, rng, params=None,
                    t_start=0.0, t_stop=30.0, record=False) -> dict:
    \"\"\"Simulate a 30-minute period, or a part of it, and return
    {'y': (y1, y2, y3, y4)}, plus 'events', 'state' and 'inputs' when record=True.\"\"\"
```

- `params`: a dict returned by `fit()`. If `None`, use the parameters in `sim/params.json`, loaded once at import.
- `state`: the system state at time `t_start`, just before any event at `t_start` is processed: `{'next_id': n, @QUEUE_KEYS@, 'servers': [s1, s2, s3], 'today': today}`. Servers: @SERVERS@.
  - `next_id`: the number of @JOBS@ that have arrived so far today. @JOBS_CAP@ are numbered 1, 2, 3, … in order of arrival within the day
  - the queues (@QUEUES@): each waiting @JOB@ is `{'id': id, 'arr': a, 'q': q, '@ATTR@': ...}`, with `arr` its arrival time and `q` the time it joined this queue; times are in minutes relative to the **period start**, so they are ≤ `t_start`. The order of the list carries no rule
  - `s1`, `s2`, `s3`: `None` if the server is free, otherwise the @JOB@ it is serving, with the same fields plus `'elapsed'` (the service already received by `t_start`) and `'total'` (the full service requirement). `total` may be `None`; then draw the remaining service time given the elapsed time. If it is given, use it. A @JOB@ whose `total − elapsed` is 0 ends at `t_start`
  - `today`: everything recorded since the start of the day up to `t_start`: `clock` = `{day, period, minutes}` with the minutes since the day began; `arrivals` = `[time, id, @ATTR@]`; `starts` = `[time, server, id, wait]`; `completions` = `[time, server, id, service time]`; `servers` = for each server `{busy, last_completion}`. Lists are oldest first, all empty at the start of a day; times are in minutes from the period start, negative if before it. It is given, you do not return it: if a rule depends on what happened earlier in the day, work it out from `today` and track what happens after `t_start` in your own variables. Do not change it
- `period`: period of the day, 0–15
- `fixed`: `{'arrivals': list or None, 'service': dict or None}`
  - `arrivals` given: the arrivals of the **whole** period, each `{'t': time, 'id': id, '@ATTR@': ...}`, times in minutes from the period start. Use exactly these (times, ids and @ATTR@) instead of simulating arrivals; arrivals before `t_start` are already in `state` and must be skipped
  - `service` given: `{"1": [...], "2": [...], "3": [...]}`, for each server the service requirements, in order, of the @JOBS@ that server **starts** at or after `t_start`; if a server's list runs out, draw further ones
  - `None`: simulate that input from your fitted model. New arrivals are numbered `next_id + 1`, `next_id + 2`, … in order of time
- `rng`: a `numpy.random.Generator`. Use it for **all** randomness
- `t_start`, `t_stop`: process every event at a time `t` with `t_start ≤ t < t_stop`. Events exactly at `t_start` are processed, and the rules are applied to the given state at `t_start` itself (a free server that may start a @JOB@ at `t_start` does so); events at `t_stop` or later are not. Compare times with a tolerance of 1e-6 minutes. The defaults simulate the whole period
- `y1` to `y4` are computed over `[t_start, t_stop)` (`y4` over the window's length)
- `record=True`: also return
  - `'events'`: a list of every event processed, in processing order, each a tuple `(time, event, id, server)` with `event` one of `'arrive'`, `'start'`, `'depart'`, and `server` 1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'`. Times are relative to the period start. @ROUTE@
  - `'state'`: the state at `t_stop` (after every event before `t_stop`), in the same format as the input `state` but without `'today'`: `next_id`, the queues, and the servers with `elapsed` measured up to `t_stop` and `total` filled in
  - `'inputs'`: `{'arrivals': [...], 'service': {"1": [...], "2": [...], "3": [...]}}`: the arrivals processed in the window, in the format of `fixed['arrivals']`, and for each server the service requirements of the @JOBS@ it started in the window, in order (given or drawn)

The simulator must not read files at call time beyond what it loads once at import (for example `sim/params.json`). It must not read `data/` at call time."""

BUILDER = """# Task: build a simulation model of a @SYSTEM@

You are a simulation modeler. Build a discrete-event simulation model of the @SYSTEM@ described below, using the historical data in `data/`. Write the model in `sim/`.

## Rules

- Work **only inside this folder**: `{folder}`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders.
- Put scratch files and test scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- The **System description is authoritative**. It is written by a separate **collector** agent and tells you what to build: the logic and, under *Input models*, the distribution family to use for each stochastic component. Implement the logic exactly as written, and use exactly the distribution families it names. Do not infer, estimate or correct any part of the logic, and do not choose other distribution families, from `data/history.jsonl` or `data/events.csv`, even if the data seems to disagree with it.
- Use the data only to estimate the parameters of the distributions named under *Input models*. Do not use the event log to check or reconstruct the logic.
- Ignore any scripts in `tmp/`.
- **First build** (no `sim/simulator.py` yet): build the model from the System description.
- **Rebuild** (`sim/` holds your model of the previous version): read this `CLAUDE.md` from disk, then the subsection `### Changes from the previous version` of the System description. **Change exactly the parts of `sim/fit.py` and `sim/simulator.py` that those lines concern, and nothing else.** Do not rewrite or restructure the rest of the code. If that subsection says `None`, change nothing and say so.

## Your job, and what is not your job

You build the model and make it **record what it does** (see *Interface*). It is tested separately. **Do not validate the model yourself.** In particular, do not:

- compare your simulator's outputs (`y1` to `y4`) with the recorded outputs;
- compare the events your simulator records with the recorded events.

Be direct. After building or changing the model:

- run `sim/fit.py` once on `data/` and save `sim/params.json`;
- run `simulate_period` once on one recorded state from `data/history.jsonl`, with `record=True`, to check that it runs and returns `y`, `events`, `state` and `inputs` in the required format.

Do nothing else: no further analysis of the data, no debug or check scripts, no other test runs. Do not change the stated logic to make outputs match the history.

Report what you built and why. Leave judging the model to the validation results.

## System description

*Not written yet. The collector writes this section: the system logic and, under Input models, the distribution family for each stochastic component.*

## Data (days 1–15)

@DATA@

@OUTPUTS@

@INTERFACE@

## How you will work

You work in rounds. When you have a version ready, end your message with a line `READY FOR REVIEW` and a short summary of what you built or changed.

After each `READY FOR REVIEW`, your simulator is tested. **The results go to the collector, not to you.** The collector decides whether the System description needs to change. When it has changed, you will be asked to build again; read this file from disk and update your model to match the new description.
"""

COLLECTOR_HEAD = """# Role: collector between the decision maker and the model builder

A decision maker (the user you are talking to) wants a discrete-event simulation model of a @SYSTEM@. In round 1 you write what the decision maker's documents say, the system logic and the distribution families, into the builder's instructions. After each round the builder's model is checked and the report comes to you. **You diagnose what the report shows and change the description**; the builder then rebuilds.

Three parties work on this model, each in its own folder:
- **you, the collector**: you read the documents and the reports, diagnose, and write the System description;
- the **builder**: it implements exactly what you write, fits the parameters and does nothing else. It never sees the reports;
- @CHECKER@: it checks the builder's model and sends its report to you, in `from_test/`.

## Rules

- Work inside this folder: `{folder}`. The only thing outside it you may touch is the builder's instruction file, `{builder_claude}`:
  - you may read it;
  - you may replace the text of its `## System description` section: everything between the `## System description` heading and the next `## ` heading;
  - **never change anything else in that file**: not the heading itself, the rules, the data, outputs, interface or "How you will work" sections, not a single character.
- Never open, list or search anything else in the builder's folder (its code, scratch files or data) or the checker's folder. The reports arrive in your own `from_test/` folder.
- **Never edit or delete anything in `documents/`.** It holds what the decision maker gave you.
- Do not write simulation code, and do not give the builder code. Describe the system in words, with exact rules.
- Do not build a simulator yourself, and do not run statistical tests of simulated outputs.
- **Round 1 is a copy.** The decision maker says what the logic is and which distribution family to fit to each input. Write exactly that. Do not choose or check anything yourself, and do not open, read or analyse anything in `data/` in round 1.
- **Data only after a report.** From round 2 on you may analyse the data (`history.jsonl`, `events.csv`) to diagnose the problems the newest report raises, and to work out what the rule or family should be. Do not use the data to look for problems the report does not raise. Put scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas.

## What you have

- `documents/`: everything the decision maker has provided, starting with `user_prompt.md`. New documents may be added at any time; read all of them.
- `data/` (days 1–15), in the format the builder sees:
@DATA@
- `from_test/round<k>.md`: the report on the builder's round-k model.
- The decision maker, in this conversation.

Outputs per period:
@OUTPUT_LIST@

"""

READ_A = """## Reading a validation report

Each report has three parts. Read them in order.

**Part 1. Logic: step replay.** For every recorded event, the builder's simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. What it did was compared with what happened. The report gives:
- mismatches per part of the logic: C1 (whether a free server starts one of the @JOBS@ it can serve), C2 (which @JOB@ is taken), C3 (which server takes it), timing (when service ends), and state bookkeeping;
- if C1 has mismatches, for each queue with mismatches, tables of the start-or-wait decisions: by each quantity of the deciding server and its station (which server, the @JOBS@ it can serve waiting and their longest wait, the @JOBS@ waiting in each queue, the free servers, the server's time since its last completion, its completions today, and the length of its spell of work without a gap that ended with its last completion), and by the pair of quantities (among these and generic quantities of the day so far: the time since the last event of each kind; for every pair of kinds, the number of one since the last of the other) that best predicts the real decisions. They show how often the server started a @JOB@, in the real system and in the model;
- if C2 has mismatches, the @JOB@ taken, real and model, by its @ATTR@ and its wait so far, and by its place in the queue;
- example mismatches with day, period, time and @JOB@ ids, which you can look up in `events.csv`;
- if there are any, the steps in which the simulator stopped with an error, with the error messages. A step with an error was not checked.

A mismatch is exact evidence: in that recorded state, the model did something the real system did not. Zero mismatches means the logic agrees with the real system in every state the history visited.

**Part 2. Input models: subtrace-conditional tests.** Each input (arrivals, service) is either fixed to its recorded values or simulated by the builder's fitted model; the model is run many times per period, and the recorded output's percentile among the runs (its PIT value) is computed. If the model is right, the PIT values are uniform. The report gives W (distance from uniform), the value W stays below 95% of the time if the model is right, a Holm-adjusted p-value, the mean PIT (above 0.5: the model underpredicts that output; below 0.5: it overpredicts) and importance shares across Arrivals, Service and Logic.

**Part 3. Input streams, checked directly.** Each recorded input stream is compared with what the builder's model itself generates for it, with Holm-adjusted p-values: arrivals per period, the gaps between consecutive arrivals, the @ATTR@ of the @JOBS@, and the service requirements of each server's @JOBS@, all together and by group. The logic does not enter this part: a rejected stream is a wrong input model even when Part 1 shows mismatches. The tables give the recorded and model mean and percentiles of each stream.

If Part 1 shows logic mismatches, Part 2 mixes logic and input-model errors and says little about the input models; Parts 1 and 3 do not. Correct what Parts 1 and 3 show **in the same round**.

"""

USE_A = """## Using a validation report: directed correction

The builder never sees the reports, so **you are the only one who can act on them**. The report says exactly where the model is wrong. Correct exactly that, **everything it flags, in one round**:

- **Part 1, a component with mismatches:** read its tables. The table by two quantities names the quantities the real decisions depend on, and its cells show the rule (where the real system starts and where it does not). Write that rule. Use the data only to pin a constant the cells bound but do not fix (for example the exact value of a threshold), with one short targeted query.
- **Part 3, a rejected stream:** change that input model as the table shows (for example separate parameters where the recorded streams differ, or a different arrival process where the gaps differ). A stream that passes stays as it is.
- **Part 2:** if Parts 1 and 3 are clean and Part 2 still rejects, use the configurations and the mean PIT to find the input or rule that is wrong.
- **An error when the simulator runs:** the builder cannot see the message. Work out what the simulator must accept or do so that the error does not happen, and state it in the description as a rule, in words.

Be direct. Do not explore the data beyond pinning what the report points to, do not re-derive what the report already shows, and do not look for problems the report does not raise. Use at most three short scripts in a round. The same problem in two reports in a row means that your last description did not fix it: state the rule differently or more exactly. Record each change in `log.md` with the lines of the report it rests on.

"""

READ_B = """## Reading a report

Each report is written by an independent reviewer who looked at the documents, the recorded data (event log and outputs) and the results of the builder's model when it runs on its own (its event logs and outputs). It lists the problems found, each with what the model does, what the real system does, the evidence and what the rule should be, then what was checked and found correct, and ends with a verdict: `VERDICT: PROBLEMS FOUND` or `VERDICT: NO PROBLEM FOUND`. In the report, times are in minutes from the start of the day and @JOBS@ are numbered within the day in order of arrival.

"""

USE_B = """## Using a report: directed correction

The builder never sees the reports, so **you are the only one who can act on them**. Correct exactly what the report raises, **every problem it lists, in one round**:

- for each problem, work out from the report (and, where it helps, the data) what the rule or input model should be, and write it;
- use the data only to check or pin what the report points to (for example the exact value of a threshold), with short targeted queries.

Be direct. Do not explore the data beyond what the report points to, and do not look for problems the report does not raise. Use at most three short scripts in a round. The same problem in two reports in a row means that your last description did not fix it: state the rule differently or more exactly. Record each change in `log.md` with the lines of the report it rests on.

"""

COLLECTOR_TAIL = """## Talking with the decision maker

- The decision maker decides. Ask when the documents do not settle something, or before you change something the decision maker stated without a report that contradicts it.
- If a report contradicts something the decision maker said, you may change the description on the report's evidence. Tell the decision maker what you changed and show the evidence; if they overrule you, change it back.
- Record every question, answer and decision in `conversation.md`, with the date.

## What you write into the builder's System description

A complete, self-contained description the builder can implement exactly, with no evidence or commentary (those go in your own files):

1. **Logic:** entities, the queues, every rule for which server starts which @JOB@ and when, when each rule is checked, the order of processing at the same instant, and the definitions of the outputs `y1` to `y4`.
2. **`### Input models`** (a subsection): every stochastic component (for example the arrival process and the service times), and for each one the distribution family to fit, how its parameters may vary (for example a separate rate per half-hour period), and anything the builder needs to know to simulate it (for example how to draw the remaining service time of a @JOB@ already in service). Give the families, not parameter values: the builder fits the parameters to the data.
3. **`### Changes from the previous version`** (the last subsection): one line per rule or input model you changed, saying what it was and what it is now, so the builder changes exactly those parts of its code. In round 1 write `None (first version)`.

After writing, read the file back and check that only that section changed.

## Each round

1. **Read** `documents/`, your `log.md` and `conversation.md`, and the newest report in `from_test/` if there is one.
2. **Diagnose** (from round 2): take every problem the report raises and work out what the description should say, as under *Directed correction*. In round 1 there is no report: skip this step.
3. **Write** the builder's System description. In round 1, copy what the documents say.
4. **Keep a copy** in `spec/round<k>.md`, with three sections: `## System description` (exactly the text you wrote), `## Changes from the previous round` (one line per change and why) and `## Open questions`.
5. **Log** in `log.md`: for each decision, its source (which document, which line of a report, which data evidence) and how sure you are.
6. **Report** to the decision maker: what you wrote and the main decisions. End with a line `DESCRIPTION READY: round <k>`.

@NOCHANGE@
"""

NOCHANGE_A = ("If a report shows no mismatch, no error, no rejected test and no rejected stream, and nothing new has come "
              "in, leave the description as it is, tell the decision maker, and end with `NO CHANGE`. If it shows any of "
              "these, do not end with `NO CHANGE`: change the description as explained under *Using a validation report*.")
NOCHANGE_B = ("If a report finds no problem, and nothing new has come in, leave the description as it is, tell the "
              "decision maker, and end with `NO CHANGE`. If it finds a problem, do not end with `NO CHANGE`: change the "
              "description as explained under *Using a report*.")

REVIEWER = """# Role: independent reviewer of a simulation model

A decision maker wants a discrete-event simulation model of a @SYSTEM@. A **collector** writes a description of the system from the decision maker's documents, and a **builder** builds the simulation model. You are the reviewer: you look at the event logs and outputs of the real @SYSTEM@ and of the simulation model, and you decide whether the model reproduces the real @SYSTEM@. If it does not, you say what is wrong and what the rule should be. Your report goes to the collector, who may then change the description.

The documents may be wrong or out of date. Judge the model against **what the recorded data show really happened**.

## Rules

- Work only inside this folder: `{folder}`. Do not open, list, search or run anything outside it, for any reason.
- Never change anything in `documents/`, `data/` or `model_results/`.
- **You review by reading.** Your tools are Read, Grep, Glob and Write (to write your report). You cannot run code or scripts.
- You do not get the model's code. Judge from the logs and outputs.
- Report only what your evidence supports. Do not report a problem that you cannot show, and do not pass a model that you have not checked.

## What you have

- `documents/`: what the decision maker provided.
- `data/` (the real @SYSTEM@, days 1–15; each day starts empty and has 16 periods of 30 minutes):
  - `events.csv`: the event log, with columns `day, time, event, id, server, @ATTR@`. Events are `arrive`, `start`, `depart`; `server` is 1, 2 or 3 for `start` and `depart` (@SERVERS@); `@ATTR@` is given on `arrive` rows (@ATTR_DESC@); `time` is in minutes from the start of the day; @JOBS@ are numbered within each day in order of arrival.@ROUTE_REVIEW@
  - `outputs.csv`: columns `day, period, y1, y2, y3, y4`:
@OUTPUT_LIST@
- `model_results/round<k>/`: the results of the round-k simulation model. It was run 10 times over 15 days; each day starts empty, and the model generates its own arrivals and service times, so its @JOBS@ are not the real ones:
  - `events.csv`: as above, with a first column `run` (1–10).
  - `outputs.csv`: as above, with a first column `run`.
  - `error.txt` instead, if the model could not be run.

## Each round

1. Look at what you need: documents, data, the model's results.
2. Check whether the model reproduces the real system: the logic (@REVIEW_CHECK@).
3. Write `reports/round<k>.md`:
   - `## Problems found`: one entry per problem, with what the model does, what the real system does, the evidence (numbers, and example days and times), and what the rule should be. Write `None` if there is none.
   - `## What I checked`: what you checked and found correct.
   - a last line with exactly one of: `VERDICT: PROBLEMS FOUND` or `VERDICT: NO PROBLEM FOUND`.
4. End your message with the same verdict line.
"""


C2_OLD = ('- if C2 has mismatches, the @JOB@ taken, real and model, by its @ATTR@ and its wait so far, and by its place '
          'in the queue;')
C2_CLASS = ('- if C2 has mismatches, for each queue with mismatches, tables of the class of the @JOB@ taken when @JOBS@ of '
            'two or more classes could be taken: by the number and the longest wait of the waiting @JOBS@ of each '
            'class, and by the pair of quantities (among these and generic quantities of the day so far, with '
            'arrivals@C2AB@ counted by class) that best predicts the real choice; they show which class the real '
            'system and the model took. Also the place in the queue of the @JOB@ taken;')


def variant(text, d):
    """Adapt a template to a system without job attributes, with job classes, or with abandonment. Systems with none
    of these get the template unchanged."""
    R = []
    if d.get('ATTR') is None:
        R += [(', each `{"t": time, "id": id, "@ATTR@": ...}` (@ATTR_DESC@), times', ', each `{"t": time, "id": id}`, times'),
              ('`{"t", "server", "id", "wait", "@ATTR@", "service"}`', '`{"t", "server", "id", "wait", "service"}`'),
              ("`{'id': id, 'arr': a, 'q': q, '@ATTR@': ...}`", "`{'id': id, 'arr': a, 'q': q}`"),
              ('`arrivals` = `[time, id, @ATTR@]`', '`arrivals` = `[time, id]`'),
              ("each `{'t': time, 'id': id, '@ATTR@': ...}`, times in minutes from the period start. Use exactly these "
               "(times, ids and @ATTR@)",
               "each `{'t': time, 'id': id}`, times in minutes from the period start. Use exactly these (times and ids)"),
              (C2_OLD, C2_OLD.replace('by its @ATTR@ and its wait so far', 'by its wait so far')),
              ('the gaps between consecutive arrivals, the @ATTR@ of the @JOBS@, and the service',
               'the gaps between consecutive arrivals, and the service'),
              ('columns `day, time, event, id, server, @ATTR@`', 'columns `day, time, event, id, server`'),
              ('; `@ATTR@` is given on `arrive` rows (@ATTR_DESC@);', ';')]
    if d.get('CLASSES'):
        R += [(C2_OLD, C2_CLASS)]
    if d.get('ABANDON'):
        R += [('`service`: its service requirement)\n',
               '`service`: its service requirement)\n  - `hangups`: the @JOBS@ who hung up in the period, each '
               '`{"t", "id", "@ATTR@", "wait"}` (`wait`: time from the call to hanging up)\n'),
              ('Events are `arrive`, `start`, `depart`;',
               'Events are `arrive`, `start`, `depart` and `abandon` (a waiting @JOB@ hangs up);'),
              ('`completions` = `[time, server, id, service time]`;',
               '`completions` = `[time, server, id, service time]`; `abandonments` = `[time, id, @ATTR@]` (the '
               '@JOBS@ who hung up);'),
              ("- `fixed`: `{'arrivals': list or None, 'service': dict or None}`",
               "- `fixed`: `{'arrivals': list or None, 'service': dict or None, 'patience': dict or None}`"),
              ('  - `None`: simulate that input from your fitted model. New arrivals are numbered',
               '  - `patience` given: `{id: patience}` for the @JOBS@ who hang up during the **whole** period, each the '
               'time in minutes from its call to hanging up (ids are strings). A @JOB@ not in it does not hang up during '
               'the period\n  - `None`: simulate that input from your fitted model; for patience, draw each @JOB@\'s '
               'patience when it calls, and for a @JOB@ already waiting at `t_start` draw it conditionally on the time '
               'it has already waited. New arrivals are numbered'),
              ("`event` one of `'arrive'`, `'start'`, `'depart'`, and `server` 1, 2 or 3 for `'start'` and `'depart'` "
               "and `None` for `'arrive'`.",
               "`event` one of `'arrive'`, `'start'`, `'depart'`, `'abandon'` (a waiting @JOB@ hangs up), and `server` "
               "1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'` and `'abandon'`."),
              ("`'inputs'`: `{'arrivals': [...], 'service': {\"1\": [...], \"2\": [...], \"3\": [...]}}`: the arrivals "
               "processed in the window, in the format of `fixed['arrivals']`, and for each server the service "
               "requirements of the @JOBS@ it started in the window, in order (given or drawn)",
               "`'inputs'`: `{'arrivals': [...], 'service': {\"1\": [...], \"2\": [...], \"3\": [...]}, 'patience': "
               "{...}}`: the arrivals processed in the window, in the format of `fixed['arrivals']`, for each server "
               "the service requirements of the @JOBS@ it started in the window, in order (given or drawn), and the "
               "patience of the @JOBS@ who hung up in the window, in the format of `fixed['patience']`"),
              ('timing (when service ends), and state bookkeeping;',
               'timing (when service ends), hang-ups (whether exactly the recorded @JOBS@ hang up at the recorded '
               'times, given their recorded patience), and state bookkeeping;'),
              ('all together and by group. The logic does not enter this part',
               'all together and by group. Patience is not compared, because it is recorded only for the @JOBS@ who '
               'hang up. The logic does not enter this part')]
    if d.get('BALK'):
        R += [('Events are `arrive`, `start`, `depart`;',
               'Events are `arrive`, `start`, `depart` and `balk` (an arriving @JOB@ who leaves at once, without '
               'joining the queue; it has no `arrive` row);'),
              ('`completions` = `[time, server, id, service time]`;',
               '`completions` = `[time, server, id, service time]`; `abandonments` = `[time, id, @ATTR@]` (the '
               '@JOBS@ who balked);'),
              ("`event` one of `'arrive'`, `'start'`, `'depart'`, and `server` 1, 2 or 3 for `'start'` and `'depart'` "
               "and `None` for `'arrive'`.",
               "`event` one of `'arrive'`, `'start'`, `'depart'`, `'balk'` (an arriving @JOB@ who leaves at once, "
               "instead of `'arrive'`), and `server` 1, 2 or 3 for `'start'` and `'depart'` and `None` for `'arrive'` "
               "and `'balk'`."),
              ('  - `arrivals`: the @JOBS@ that arrived in the period,',
               '  - `arrivals`: the @JOBS@ that arrived in the period (those who balked too),')]
    for a, b in R:
        text = text.replace(a, b)
    return text


def fill(text, p):
    d = INFO[p]
    rep = {**{k: v for k, v in d.items() if isinstance(v, str)},
           'JOBS_CAP': d['JOBS'].capitalize(),
           'OUTPUT_LIST': '\n'.join(f'  - {o}' for o in d['OUTPUTS']),
           'ROUTE_REVIEW': (' ' + d['ROUTE'].replace(' (its `q` becomes that time; there is no separate event)',
                                                     ' (there is no separate event)')) if p != 'p10' else '',
           'C2AB': ' and hang-ups' if d.get('ABANDON') else ''}
    for k, v in (('DATA', DATA), ('INTERFACE', INTERFACE),
                 ('OUTPUTS', OUTPUTS_HDR + '\n'.join(f'- {o}' for o in d['OUTPUTS']))):
        text = text.replace(f'@{k}@', v)
    text = variant(text, d)
    for _ in range(3):
        for k, v in rep.items():
            text = text.replace(f'@{k}@', v)
    assert '@' not in text.replace('@anthropic', ''), [l for l in text.splitlines() if '@' in l][:3]
    return text


def write(p):
    out = ROOT / 'problems' / p / 'agents'
    out.mkdir(exist_ok=True)
    (out / 'builder_CLAUDE.md').write_text(fill(BUILDER, p), encoding='utf8')
    a = COLLECTOR_HEAD.replace('@CHECKER@', 'the **validation team**') + READ_A + USE_A + \
        COLLECTOR_TAIL.replace('@NOCHANGE@', NOCHANGE_A).replace('as under *Directed correction*',
                                                                 'as under *Using a validation report*')
    b = COLLECTOR_HEAD.replace('@CHECKER@', 'an independent **reviewer**') + READ_B + USE_B + \
        COLLECTOR_TAIL.replace('@NOCHANGE@', NOCHANGE_B).replace('as under *Directed correction*',
                                                                 'as under *Using a report*')
    (out / 'collector_A.md').write_text(fill(a, p), encoding='utf8')
    (out / 'collector_B.md').write_text(fill(b, p), encoding='utf8')
    (out / 'reviewer_CLAUDE.md').write_text(fill(REVIEWER, p), encoding='utf8')
    print('written', out)


if __name__ == '__main__':
    for p in INFO:
        write(p)
