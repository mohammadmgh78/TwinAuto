# History of the comparison (2026-12-11 to 2026-12-15)

How the procedure and the comparison got to their final form; the current design is in `README.md`. The arms `twostage`, `review`, `replay2` and `staged`, their result folders (`results/compare_2026-12-11/`, `results/agent_runs_P1_P5*`), the judge and the agent-free scripts of `logic_check/` named below were deleted on 2026-12-15; this file is what remains of them.

Decided with the user on 2026-12-11. The reviewer is the paper's arm B, unchanged except that it may also **read the
model's code** (user's instruction: "you can review the code", with no statistical tools: no distributions, no
subtrace-conditional tests, no replay). It still cannot run code (Read, Grep, Glob, Write; no Bash) and gets nothing of
our test. B2 (`review2`: code + Bash) was not used, since it counts as an enhanced baseline.

## Problems: four errors each

The documents are `prompts/case4.md`: the paper's documents (one logic error and one input error) plus a second input
error. A fourth error, a calculation error in the code, cannot be planted through documents. It is planted by hand in
a **shared first model**.

| Problem | Logic error (documents) | Calculation error (planted in the code) | Input errors (documents) |
|---|---|---|---|
| P1 call centre, balking (`p08b`) | c = 5 always (no 2-minute cut-off after a Standard balk) | the agent is not made idle after a call ends (its departure moves to infinity) | one service law for both classes; one rate per class for the whole day |
| P2 help desk (`p09u`) | Agent 3 leaves the phones at once | the waiting callers' wait clocks restart when a call starts | one service law for all agents; one call rate for the whole day |
| P3 repair shop (`p10`) | no breaks | a finished job goes back into the queue | a law per job type only; job types equally likely |
| P4 clinic (`p11`) | urgent always first (no aging) | a triaged patient does not join the doctor queue | single Poisson arrivals; one consultation law for both urgencies |
| P5 warehouse (`p12`) | a free picker starts at once (no batching) | a picked order keeps its arrival time as its pack-queue time | one pick law for all sizes; exponential pack time |

These are the errors of the agent-free two-stage runs (`logic_check/staged_multi.py`, `staged_p1.py`).

**Shared first model** (`experiment.py shared`): one collector round 1 (a copy of the documents, with `collector_B.md`;
round 1 does not depend on the report) and one builder round 1, per problem. Then `common/plant.py` plants the
calculation error as a plain edit with no comment. The diff is in `results/agent_runs_<p>/<P>_L1_shared_rep0/planted.diff`.
Every run of both arms starts from this model in round 1. The collector's first turn is then in round 2, in a fresh
session told that it wrote round 1 earlier. The cost of the shared round is counted once per problem, not per run.

## Arms

- **`twostage`** (ours): collector → builder → our test, as arm S, with two stages:
  1. Stage 1 is the step replay: 95% match rate per component, surrogates for C1/C2 below it, the run stops if no
     surrogate reaches 95%. It runs with `--full-state`: the state just before each next event is compared in full,
     including the arrival and queue-entry times of every waiting job, as the event-level replay of the procedure
     does. Without it, the step replay compares only ids and remaining service.
     Calculation first, as in the procedure (r1 fixes the calculation, r2 learns the surrogate), in two parts:
     - A decision that differs because the model's state is wrong counts as state bookkeeping, not as C1/C2. This is
       when the model starts a job that is not waiting in the real state, or a server that starts in reality still
       holds a job whose service has ended. The event-level replay classifies these as calculation errors.
     - No surrogate is fitted in a round in which bookkeeping or timing is below 95% (or a step errs).

     Both were added after a first launch, in which P3's planted error (a finished job goes back into the queue)
     showed as C2 mismatches. That fitted a C2 surrogate, which cannot reach 95% on P3, and stopped the run in
     round 1. The two launches were stopped and every run was restarted (`results/compare_2026-12-11/aborted_start.json`,
     $0.06 of agent turns).
  2. Stage 2 is the joint output test (`common/joint_test.py` = `logic_check/stage2.py`, R = 100, B = 30, a
     leave-one-out null, Holm). It reports each configuration's W, bound and p; importance; and the mean marginal PIT
     per output (for direction).

  Instructions: `collector_T.md` and `builder_S_CLAUDE.md`.
- **`reviewc`**: the paper's arm-B loop, with `reviewer_code_CLAUDE.md` (a read-only copy of the model's `sim/` in
  `model/sim/`, replaced every round) and `collector_Bc.md` (one sentence on what the reviewer used).

Common to both: Haiku 5.5, at most 8 rounds, the loop rules of 2026-12-05, 3 runs per arm and problem.

## Scoring (the same for both arms, and for the shared first model)

- **On the held-out days 16–30:**
  - the full test (`run_test.py --split certify --inputs --full-state`): logic mismatch steps, the 12 one-output tests
    rejected, and the input streams rejected;
  - the joint output test: configurations rejected.
- **Blind judge:** `common/judge_compare.py`, the first model and the 6 finals per problem. The reference for the true
  structure comes from the agent-free runs (`judge_staged`).
- **Usage:** tokens, cost and time per agent and round (`experiment.py usage`), plus the time of each test.

## Changes to shared code (backward compatible)

- `common/replay.py`: `FULL_STATE` (default off) and `full_state_diff`.
- `common/run_test.py`: the `--full-state` flag. Both are deployed to `C:/TwinAutoRuns/P{09U,10,11,12}_test`.
  `P08B_test` is new.
- `common/surrogate_fit.py`: balks count as abandonments in the generic features. They are an event of a balking
  system and were left out by an `ABANDON`-only check. With this, P1's c2 surrogate reaches 98.8% out of sample
  (87.1% without).
- `common/texts.py` and `make_staged.py`: P1 balking (`p08b`) agent files.
- `common/free_runs.py`: the class column on `balk` rows, and `today` with abandonments for balking systems.
- `common/experiment.py`: the arms `twostage` and `reviewc`, `shared`, `setup_seeded`, `joint_part`, and full-state and
  joint held-out scoring in `post`.
- `common/replay.py` (full-state mode only): a decision that differs because the model's state is wrong counts as
  state bookkeeping (see Arms). `common/surrogate_fit.py`: a one-leaf tree when the fitting data hold one class only.

## Results

`results/compare_2026-12-11/` (results.md, results.csv, stats.md, figures F1–F7; judge logs). Total spend $11.6:
- runs: ours $3.04, review $7.15;
- shared first models: $0.17;
- judge: $1.14;
- aborted starts: $0.06.

Points to know when reading them:
- **P1 rep 1 (ours):** the builder fixed the planted error only on the path for calls whose service ends at the
  period start, and kept it in the event loop. The step replay starts each step from the real state, so every release
  after a completion goes through the fixed path and the loop's error never shows in stage 1. Stage 2 rejected 3/3
  and put 99.9% of the distance on the logic, but the collector could not find the error in the description and stopped.
  This is a limit of one-step replay: code run only after the first event of a step is not checked.
- **P3 rep 2 (ours):** stopped by the procedure's own rule. Calculation was at 100%, but no surrogate learned the job
  choice (c2) to 95% (best 93.5%).
- **P2:** the documented logic error passes stage 1 (C1 97.8%), so only stage 2 can show it.

## Launch 2 (after the first results): three changes, both arms rerun

Launch 1's summary is kept in `results/compare_2026-12-11/launch1_before_fixes/` (agent spend $10.19). Its poor runs of our
arm came mostly from a blind spot of the step replay, not from the procedure. The changes:

1. **Step replay, completions inside the model's event loop** (`common/replay.py`, full-state mode only).
   - The problem: a step started the model at the real event instant. A job whose service ends at that instant then had
     no service left, so the model's start-of-period code ended it, and the event loop's completion code was never
     checked.
   - What happened in launch 1: the planted errors of P1, P3 and P4 are in that code. The builders fixed the
     start-of-period copy and kept the event loop's (P1 rep 1, P3 reps 2 and 3, P4 rep 2).
   - The fix: for a step with a real completion or abandonment, whose previous step matched, the model now starts
     shortly before the instant (half the gap to the previous event, at most 0.01 min). The completion runs through
     the event loop, and a model event before the instant is a timing mismatch.
   - Check on launch 1 models: the true models and the corrected models stay at 0 mismatches; the four with the kept
     error now fail state bookkeeping (441–3245 steps).
2. **Stop rule** (`common/experiment.py`, both arms).
   - A collector's "no change" no longer ends a run while the last report is not clean. The collector is asked once
     more. If the description is still unchanged, the round passes with the same model and report (no build, no test).
   - A run ends when its report is clean (ours: stage 1 passes and no subtrace-conditional configuration test of
     stage 2 rejects; review: the reviewer lists no problem), at the round limit (8), or by the procedure's surrogate
     rule (no surrogate reaches 95%).
   - A test that crashes (launch 1: out of memory in P2 rep 1's stage 2) is run again, up to twice.
3. **Accuracy against the truth: the multivariate Wasserstein distance to the true model** (`common/w2_truth.py`),
   which replaces the LLM judge.
   - Draws: per held-out period, R = 100 draws of (y1..y4) from the final model and from the true model (the harness
     simulator with `TRUE_PARAMS`, which generated the history), both started from the recorded state with every
     input simulated.
   - Distance: exact W2 by optimal assignment, with outputs scaled by the true model's standard deviation; mean over
     periods.
   - Periods: a period is skipped when an output of the true model is undefined in a draw. An undefined output of the
     candidate in a kept period counts as -1, as in the tests.
   - Noise floor: the true model against itself.

### Launch 2: what happened while it ran, and how it is counted

- **Network outage.**
  - What happened: the machine slept from 2026-12-11 22:49:14 to 2026-12-12 07:37:12 (no log line in between). On waking,
    the API was unreachable (ENOTFOUND). Five runs failed when an agent turn errored three times: P1 ours rep 3, P5
    ours rep 3, and the reviewer's P2, P4 and P5 rep 3. They had completed 1–6 rounds.
  - How it was handled: they were resumed from their last completed round (`experiment.py run` continues
    `rounds.json`) and scored as usual.
- **Time.**
  - Definition: a run's time is the sum of its rounds' durations, for every run. This is equal to the wall time for
    uninterrupted runs; a resume restarts the run's own clock.
  - Outage: the sleep window is not counted. Two rounds were in their checking step across it: P2 ours rep 3 (joint
    test, rerun after a crash) and P2 review rep 3 (the reviewer's turn).
- **Held-out joint test.**
  - What happened: three post-run joint tests were cut by the sleep (P2 and P4 ours rep 3, P1 review rep 3).
  - How it was handled: they were rerun with the same code and data (`common/rejoint.py`; each takes 1.5–2 min).
- **Pooled distance to the true model.**
  - Scale: as a multiple of each problem's noise floor (the true model against itself), since the floors differ by
    problem (0.22–0.74). The summary is the median.
  - Test: the permutation test uses the distance's rank among the six runs of the problem. A single broken model
    (P1 ours rep 2, 52 times the floor) decides a mean, even of logs.
- **Spend:** the runs cost $16.2 by the agents' transcripts ($14.8 by the ledger), shared first models aside.

## 2026-12-12: arm 'twofix', the two-stage procedure with a logic fixer

Change decided with the decision maker: one agent corrects every logic problem, and the collector corrects input
models only.
- **Logic fixer** (`fixer_CLAUDE.md`, written by `common/make_twofix.py`):
  - gets a copy of the model's code, the System description, the stage-1 report and the training data;
  - edits `sim/simulator.py` directly and checks it with `check_logic.py`, the same step replay on days 1–15 with
    every mismatching step listed;
  - may not change `fit.py` or `params.json` (the harness puts them back if it does).
- **Routing:** the fixer acts when stage 1 does not pass (decisions, timing, state bookkeeping, errors, wiring a
  surrogate), and when stage 2 rejects with the largest importance share on the logic. The collector (`collector_F.md`)
  acts only when stage 2 rejects with the largest share on an input process. A fixer round has no collector or
  builder turn.
- **Unchanged:** the shared first models, stage 1 and stage 2, the stop rule, the held-out scoring and the distance
  to the true model. The other two arms were not rerun. Their distances are recomputed with the same draws, and the
  values are identical.
- **Harness:** a stage that crashes three times now stops the run (it can be resumed) instead of producing a report.
- **First batch aborted:** 12 runs in parallel ran out of memory, so stage 2 crashed and those reports reached the
  collector. All 15 runs were reset and rerun 5 at a time. The aborted batch cost $0.63
  (`results/compare_2026-12-12/aborted_batch1.json`).

Results are in `results/compare_2026-12-12/` (`results.md`, `results.csv`, `stats.md`, `figures/`, `w2_*.json`).
- **Runs:** all 15 ended clean, in 2–4 rounds. Median $0.053, 13.1 min and 1.1M tokens per run; $0.78 in all, of
  which $0.52 was the fixer.
- **Accuracy:**
  - exact held-out logic in 12 of 15 runs; P1's 12 mismatches are the C2 surrogate;
  - held-out tests rejected 0.60 on average;
  - median distance 1.31× the noise floor.
- **Against the LLM reviewer:** all accuracy measures p ≤ 0.0014, and cost and tokens p < 0.0001. Time 13.1 against
  21.5 min (median), p = 0.053.
- **Against launch 2's two-stage arm:** the same median distance (1.31), with a lower spread (rank p = 0.33). Cost is
  2.7 times lower and time half. P1 rep 2's broken model (52× the floor) is gone; the worst P1 run is now 2.6×.
- **Still open:** P2 stays at 2.2× in every run (one flat arrival rate; stage 2 pools periods), and every P1 model
  pools service times across classes (weaknesses 1 and 4 of 2026-12-12).

## 2026-12-15: the description follows the code, a rising Stage-1 threshold, and a rerun of 'twofix'

- **The logic fixer keeps the System description in line with the code.** It rewrites every rule it changes in
  `description.md`, and the harness puts that description back into the builder's CLAUDE.md in the same round.
- **Rising Stage-1 threshold.** Every Stage-2 rejection with the largest importance share on the logic raises the
  Stage-1 threshold by one point (95%, 96%, ..., at most 99%); surrogates keep 95%.
- **Cost cap after a reset.** Setting a run up again appends a reset row to the ledger; the cap counts from it.
- **Rerun.** The 15 runs of `twofix` were deleted and rerun from the same shared first models, in one launch, 5 at a
  time (`results/compare_2026-12-12/launch_2026-12-15.log`). All 15 ended with both stages passing, in 2–4 rounds;
  the fixer updated the description in every run; Stage 2 never put the largest share on the logic, so the threshold
  stayed at 95%. The `reviewc` runs and the shared first models are unchanged; the distances of all candidates were
  recomputed with seeds fixed by name (`w2_truth.SEED_OF`), which gives the same draws as before.
- **Clean-up.** The other arms, the judge, the agent-free scripts and their results were deleted; `summarize.py`
  was replaced by `plots.py` (whose F3 now includes the fixer's cost); `make_test_dir.py` builds the test folders.
