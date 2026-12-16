# The paper's experiment: validation as feedback against LLM review (P1–P5)

This folder holds everything behind the paper's results: the five problems, the test (step replay and joint
subtrace-conditional test), the agent instructions, the loop that runs the agents, and the scripts that score and
summarise the runs. The paper's numbers are made from the result files by `paper_build/scripts/make_numbers.py`.
`HISTORY.md` records how the procedure got here (earlier arms and launches, whose files were deleted on 2026-12-15).

## Problems

Five discrete-event systems; each has a true simulator (`problems/<p>/harness/`, never shown to an agent), a history
of 30 days × 16 half-hour periods generated from it (`problems/<p>/data/history.pkl`), and the decision maker's
documents (`problems/<p>/prompts/case4.md`). Days 1–15 are used in the loop; days 16–30 are held out.

Every problem has four errors: one in the operating rules and two in the input models, written into the documents,
and one in the code, planted by hand in the shared first model.

| Paper | Folder | Logic error (documents) | Calculation error (planted in the code) | Input errors (documents) |
|---|---|---|---|---|
| P1 call centre, balking | `p08b` | c = 5 always (no 2-minute cut-off after a Standard balk) | the agent is not made idle after a call ends | one service law for both classes; one rate per class for the whole day |
| P2 help desk | `p09u` | Agent 3 leaves the phones at once | the waiting callers' wait clocks restart when a call starts | one service law for all agents; one call rate for the whole day |
| P3 repair shop | `p10` | no breaks | a finished job goes back into the queue | a law per job type only; job types equally likely |
| P4 clinic | `p11` | urgent always first (no aging) | a triaged patient does not join the doctor queue | single Poisson arrivals; one consultation law for both urgencies |
| P5 warehouse | `p12` | a free picker starts at once (no batching) | a picked order keeps its arrival time as its pack-queue time | one pick law for all sizes; exponential pack time |

## The two arms

Both start every run from the problem's **shared first model**: one collector turn and one builder turn on the
documents, then the calculation error planted by `common/plant.py`
(`results/agent_runs_<p>/<P>_L1_shared_rep0/planted.diff`). Every agent is Claude Haiku 5.5, headless, in its own
folder; at most 8 rounds; 3 runs per arm and problem.

- **`twofix`, ours (validation as feedback).** Each round the model is checked on days 1–15:
  1. **Stage 1, step replay** (`run_test.py --parts replay --full-state`): the model is restarted in the recorded
     state before every recorded event and compared with what happened; each mismatch is classified (C1 start or wait,
     C2 which job, C3 which server, timing, state bookkeeping, error). It passes when every part matches in at least
     95% of the cases and no step errs. The threshold rises one point for every earlier Stage-2 rejection with the
     largest share on the logic, up to 99% (`gate()` in `experiment.py`). A C1 or C2 decision below 95% gets a
     surrogate (`surrogate_fit.py`), once timing and bookkeeping pass; if no surrogate reaches 95%, the run stops.
  2. **Stage 2, joint subtrace-conditional test** (`joint_test.py` → `logic_check/stage2.py`; R = 100, B = 30,
     leave-one-out null, Holm), only if Stage 1 passes, with the importance of each input process and of the logic.

  Who acts on the report (`route()` in `experiment.py`):
  - the **logic fixer** (`fixer_CLAUDE.md`): when Stage 1 fails, or when Stage 2 rejects with the largest share on
    the logic. It edits `sim/` with `check_logic.py` (the step replay) as its tool, at most 10 checks; the harness puts
    back `fit.py` and `params.json` if it changes them. It rewrites every rule it changes in `description.md`, which
    then replaces the builder's System description;
  - the **collector** (`collector_F.md`): when Stage 2 rejects with the largest share on an input process. It changes
    that input model in the System description; the **builder** (`builder_S_CLAUDE.md`) changes only what is listed.

  A run ends when both stages pass, when no surrogate reaches 95%, or after 8 rounds.
- **`reviewc`, LLM review.** The same collector rules and builder (`collector_Bc.md`, `builder_CLAUDE.md`); the
  check is a reviewer (`reviewer_code_CLAUDE.md`; Read, Grep, Glob, Write, no Bash) that sees the documents, the
  recorded event log and outputs, the event logs and outputs of 10 free runs of the current model
  (`free_runs.py`), and a read-only copy of its code, and nothing of our test. A run ends when the reviewer finds no
  problem, or after 8 rounds.

In both arms, a collector that leaves the description unchanged while the report still flags a problem is asked once
more; if it still does not change it, the round passes with the same model and report.

## Scoring (the final model of every run, and the shared first model)

- On the held-out days (`post` in `experiment.py`): the step replay (exact logic = no mismatch), the 12
  one-dimensional subtrace-conditional tests (4 outputs × 3 configurations, R = 20), the input streams, and the joint
  test.
- Distance to the true model (`w2_truth.py`, `w2_compare.sh`): per held-out period, 100 draws of the output vector
  from the candidate and from the true model, exact W2 with outputs scaled by the true model's standard deviation;
  mean over periods, reported as a multiple of the noise floor (the true model against itself). Each candidate's
  random seed is fixed by its name (`SEED_OF`).
- Usage: tokens (input, output, cache read and write), cost and time of every agent turn (`experiment.py usage`), and
  the time of every check.

## Running it, in order

From this folder (`experiments/method_p10_12`). Agent workspaces and test folders live in `C:/TwinAutoRuns`;
results in `results/` of the project.

```
python -I common/make_history.py <p>                 # the history (already in problems/<p>/data/)
python -I common/make_test_dir.py <p>                # the test folder C:/TwinAutoRuns/<P>_test
python -I common/texts.py                            # agent instructions: builder, collector_A/B, reviewer
python -I common/make_staged.py                      #   -> collector_S, builder_S_CLAUDE
python -I common/make_compare.py                     #   -> collector_T, reviewer_code_CLAUDE, collector_Bc
python -I common/make_twofix.py                      #   -> collector_F, fixer_CLAUDE
python -I common/experiment.py shared --problem <p>  # the shared first model; then plant.py (see its docstring)
python -I common/experiment.py setup --problem <p> --arms twofix reviewc --reps 1 2 3
python -I common/launch_compare.py p08b p09u p10 p11 p12        # all runs (5 at a time), post and usage
sh common/w2_compare.sh p08b p09u p10 p11 p12                   # distance to the true model
python -I -X utf8 common/summarize_compare.py                   # tables, permutation tests, figures
```

Setting a run up again deletes nothing by itself: remove `C:/TwinAutoRuns/<P>_L1_<arm>_rep<k>` and
`results/agent_runs_<p>/<P>_L1_<arm>_rep<k>` first. Setup appends a reset row to the problem's `ledger.jsonl`, so the
per-run cost cap ($5) counts only the new run.

## Files

| Path | What it is |
|---|---|
| `common/experiment.py` | The loop: setup, run, post (held-out scoring), usage; routing, fixer turn, cost cap |
| `common/launch_compare.py` | Runs every pipeline of the given problems and arms in parallel |
| `common/run_test.py`, `replay.py`, `runner.py`, `stats.py`, `attribution.py`, `export.py`, `netsim.py`, `today.py` | The test; copied into each test folder by `make_test_dir.py` |
| `common/joint_test.py`, `logic_check/stage2.py`, `logic_check/diagnose.py` | Stage 2, the joint test |
| `common/surrogate_fit.py`, `surrogate_rt.py` | Surrogate rules: fitting, and the runtime the builder's model uses |
| `common/fixer_tools/check_logic.py` | The logic fixer's tool (the step replay on its own copy of the code) |
| `common/free_runs.py` | What the LLM reviewer sees: the real data and 10 free runs of the model |
| `common/texts.py`, `make_staged.py`, `make_compare.py`, `make_twofix.py` | Write `problems/<p>/agents/*.md`, each from the previous |
| `common/make_history.py`, `plant.py`, `make_test_dir.py` | The history, the planted error, the test folder |
| `common/w2_truth.py`, `w2_compare.sh` | Distance to the true model |
| `common/summarize_compare.py`, `plots.py` | `results/compare_2026-12-12/`: results.md/csv, stats.md/json, figures F1–F7 |
| `problems/<p>/` | `problem.py` (the test's view of the system), `harness/` (true simulator and fit), `data/`, `prompts/`, `agents/` |
| `logic_check/FRAMEWORK.md`, `framework/framework.tex`, `DIAGNOSIS_pseudocode.md` | The event-level framework behind the step replay |

## Results

- `results/agent_runs_<p>/<P>_L1_<arm>_rep<k>/`: one folder per run, with `rounds.json` (every round: who acted,
  the check's result, the Stage-1 threshold), `post.json` (held-out scores), the reports, every agent transcript and
  reply, and a snapshot of the model of every round.
- `results/agent_runs_<p>/ledger.jsonl`: the cost of every agent turn.
- `results/compare_2026-12-12/`: the summary, the permutation tests, the distances (`w2_<p>.json`) and the figures.
