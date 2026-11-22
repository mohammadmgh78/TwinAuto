# TwinAuto: Technical Guide

*How the project is built and run, so you can follow and reproduce every step. Results are in [reports/REPORT.md](reports/REPORT.md). The level-by-level summary is in [reports/EXPERIMENT_LEVELS.md](reports/EXPERIMENT_LEVELS.md). Last updated 2026-11-16.*

All commands run from the project folder (`C:/A&M/ICML/TwinAuto`) with `python -I` (isolated mode). Agent folders live **outside** the project, in `C:/TwinAutoRuns/`.

---

## 1. The idea in one paragraph

A trusted **reference simulator** plays the real system and generates a 30-day history. A coding **agent** sees days 1–15 and a (possibly wrong) description, and writes a simulator. Our trusted **engine** validates that simulator from outside the agent's folder, using subtrace-conditional validation. In the feedback arm, the results are sent back to the agent each round. At the end we evaluate on the held-out days 16–30, which no agent ever sees, and compare against the reference.

## 2. Folder layout

```text
TwinAuto/
  TECHNICAL.md, EXPERIMENTS.md (original plan, out of date), TwinAuto_Project_Draft_v1.md (proposal)
  problems/<P>/                  one folder per test problem (P01 … P05)
    reference/sim.py             ground-truth simulator (the "real system")
    reference/make_history.py    generates data/history.pkl
    data/history.pkl             {'repair': days 1–15, 'certify': days 16–30, 'true_model', 'fitted_model', 'seed'}
  experiments/agent_env[_pXX]/   builds the agent folders for each problem
    task_template.md             TASK.md template (rules, data format, interface, rounds)
    descriptions.md              system descriptions (correct / vague / incorrect)
    feedback_paragraphs.md       what each arm is told about review
    make_envs.py                 writes C:/TwinAutoRuns/<run>/ folders
    export.py (agent_env only)   writes history records in the agent's file format
  engine/                        trusted test engine. Agents never see it
  results/                       calibration outputs, E0 results, and results/agent_runs/<run>/ per agent
  reports/                       REPORT.md, figure scripts, figures/
  external/Subtrace_Conditional/ your original notebooks (source of the ported methods)
```

## 3. Data and interface

**History record** (one per 30-minute period, 16 per day, each day starts empty):
- `day`, `period`
- `state` at the period start: queue and servers
- input traces: `arrivals` (P01), or `arrivals_premium`, `arrivals_standard` and `service` (P02–P05)
- outputs `y = (y1, y2)`
- an event log (P01–P04 only)
- hidden variables (`theta_day`, callback flags) kept internally, never exported to agents

**What the agent's folder holds** (`export.py`):
- `data/history.jsonl`
- `data/events.csv`, except in P05 (`NO_EVENT_LOG = {'P05'}`)
- `data/daily_cutoff.csv`, for the correct prompt of P03b only

**The agent must write:**
- `sim/fit.py`: `fit(data_dir) -> dict`. Estimates the input models from any folder in that format.
- `sim/simulator.py`: `simulate_period(state, period, fixed, rng, params=None) -> {'y': (y1, y2)}`.
  - `fixed[name]` is either a historical trace (use it) or `None` (simulate it).
  - When service is simulated, the remaining service of jobs already running is withheld (`total=None`).

**Who controls what:** the engine decides which inputs are fixed ([engine/runner.py](engine/runner.py) `_inputs_for`). Agents never write the code that injects traces.

## 4. The engine, module by module

| Module | What it does | Method source |
|---|---|---|
| [problems.py](engine/problems.py) | Registry: data path, input names, factor labels per problem. Lists the 2^S configurations | — |
| [runner.py](engine/runner.py) | `run_config`: R replications of every period from its recorded start state, for one configuration. With a list of models, replication r uses refit member `r mod n` (balanced) | Extended paper §2.2 |
| [stats.py](engine/stats.py) | Randomized rank PIT (exactly uniform under H0 for any R; handles ties and NaN as a low atom), W₁ to U(0,1), Monte Carlo p-value, Holm | §2.2–2.3 |
| [joint.py](engine/joint.py) | Joint test of (y1, y2): bivariate Gaussian KDE (Silverman), closed-form Rosenblatt PIT, W₂ to a T-point Halton set by Hungarian matching. Null from the model's own replications (leave-one-out, or other refit members). `bootstrap_w2` for attribution | Your NRL bivariate notebook |
| [uncertainty.py](engine/uncertainty.py) | Calibrated null for estimated input models: day-bootstrap refits; one member acts as the stand-in truth | New (fixes the false alarms in E0) |
| [attribution.py](engine/attribution.py) | Bootstrapped W per configuration → dataset with binary factors (inputs and Logic). Adds the anchor row (all historical, real logic, W = 0). Regression-tree importance plus a linear model | Extended paper §3.2–3.3 |
| [logic.py](engine/logic.py) | Full-trace exceedance test (share of \|y − ỹ\| > ε ≤ γ) and event-log agreement | §3.1 |
| [env_validate.py](engine/env_validate.py) | **The validator.** Loads the agent's sim, reruns its `fit()` on 20 day-bootstrap resamples (`N_REFITS`), runs the 2^S − 1 stochastic configurations (full replay is not tested), and reports W, p, Holm p and importance. Writes `round<k>.json/.md`, which is the feedback the agent sees. `--joint` selects the W₂ test; `--seeds n` averages over seeds | — |
| [env_evaluate.py](engine/env_evaluate.py) | Final held-out evaluation (split `certify`) plus rule probes (`probes_p0x`: synthetic states that test the dispatch rule directly). Writes `final_eval.json` | — |
| [sharpness.py](engine/sharpness.py) | CRPS, mean predictive SD and 90% coverage per configuration, held out. A calibration test passes vague models; this measures accuracy | New (added for P05) |
| [round_snapshot.py](engine/round_snapshot.py) | Copies the agent's `sim/` to `round<k>_sim/` and runs the probes | — |
| [isolated_agent.py](engine/isolated_agent.py) | Runs one agent round as a headless `claude -p` process in the agent's folder: clean environment, no MCP, no web, no subagents, only Bash/Read/Write/Edit/Glob/Grep. Later rounds use `--resume`. Saves `transcript_round<k>.jsonl` and `reply_round<k>.md` | New (P05; earlier pilots used subagents) |
| [agent_loop.py](engine/agent_loop.py) | Drives one agent for up to 8 rounds: agent reply → snapshot → validate (feedback arm) or neutral prompt (no-feedback arm) → next round, until `FINAL`. Logs to `loop.log` | — |
| [agent_steps.py](engine/agent_steps.py) | Turns transcripts into a readable `agent_steps.md` (each action and its stated purpose, no code) | — |
| [e0.py](engine/e0.py), [e0_attribution.py](engine/e0_attribution.py), [power_check.py](engine/power_check.py) | P01 harness checks: type I error, planted faults, attribution, cost in power of the calibrated null | — |
| [p02_check.py](engine/p02_check.py), `calibrate_p03c.py`, `calibrate_p04.py`, `calibrate_p05.py` | Before any agent runs: with the **true input models**, does the test reject the described or partly fixed logic and accept the true logic? Used to choose load and mechanism strength | — |

## 5. The validation statistic, step by step

For each configuration A (a subset of inputs fixed to history, at least one simulated):
1. For each period t, run R = 100 replications from the recorded start state. Fixed inputs come from history; the others come from the agent's model. Each replication uses one of the 20 refits of the agent's `fit()`.
2. Convert the observed output to a PIT:
   - **univariate:** a randomized rank among the replications;
   - **joint:** Rosenblatt (y1, then y2 given y1) from the KDE.
3. Pool the T = 240 PIT values and compute the distance to uniform: W₁ (univariate) or W₂ (joint, against a Halton set).
4. Compute the p-value against the calibrated null, built by treating one refit member as the truth and scoring the others against it.
5. Apply Holm's correction across the 7 configurations. Any Holm p < 0.05 counts as a rejection.
6. **Attribution:** compute bootstrapped W per configuration, plus the full-replay row (candidate logic, untested) and the anchor row (W = 0). Fit a regression tree on the factors (inputs, Logic) and report the importance shares.

Feedback runs and the held-out evaluation repeat this with 3 and 5 seeds respectively, and report the mean and range.

## 6. Running one experiment end to end (P05 as the example)

1. **Generate the history** (once per problem):

   ```bash
   python -I problems/P05_callcenter/reference/make_history.py
   ```

2. **Calibrate** (optional, done before agents). This checks that the test separates true from wrong logic:

   ```bash
   python -I engine/calibrate_p05.py --load 0.80 --variant described
   ```

   Output goes to `results/P05_calibration/`.
3. **Build the agent folders** (feedback and no-feedback × replicates):

   ```bash
   python -I experiments/agent_env_p05/make_envs.py --root C:/TwinAutoRuns --reps 3
   ```

4. **Run each agent through its rounds** (isolated process, up to 8 rounds):

   ```bash
   python -I engine/agent_loop.py --problem P05 --folder C:/TwinAutoRuns/P05_incorrect_feedback_rep1 --arm feedback
   ```

5. **Evaluate held out** (days 16–30, joint test, 5 seeds, plus rule probes where defined):

   ```bash
   python -I engine/env_evaluate.py --problem P05 --folder C:/TwinAutoRuns/P05_incorrect_feedback_rep1 --joint --seeds 5
   ```

   The result is written to `final_eval.json` (`probes` and `heldout`).
6. **Measure sharpness:**

   ```bash
   python -I engine/sharpness.py --problem P05 --folder C:/TwinAutoRuns/P05_incorrect_feedback_rep1
   ```

7. **Write the step logs:**

   ```bash
   python -I engine/agent_steps.py --runs P05_incorrect_feedback_rep1
   ```

8. **Make the figures:**

   ```bash
   python -I reports/make_figures_joint.py --problem P05
   ```

   P01–P03b use `make_figures*.py`.

**Reference baseline:** `C:/TwinAutoRuns/<P>_reference/sim/` wraps the true `reference/sim.py` in the agent interface. It uses fitted arrival rates and, for P05, the true base lognormal. It is evaluated with the same commands, so agents are compared against the best achievable model and not against zero.

## 7. What each run folder contains (`results/agent_runs/<run>/`)

| File | Meaning |
|---|---|
| `round<k>.md / .json` | Validation sent to the agent after round k (feedback arm), on days 1–15 |
| `round<k>_sim/`, `round<k>_probes.json` | Snapshot of the agent's code and rule probes at round k |
| `message_round<k>.md`, `reply_round<k>.md` | What we sent and what the agent replied (isolated runs) |
| `transcript_round<k>.jsonl`, `session_id.txt`, `loop.log` | Raw agent stream, session id to resume, loop progress |
| `agent_steps.md` | Readable log of the agent's actions |
| `final_eval.json` | Held-out result (days 16–30). `*_v1.*` files are earlier versions kept after re-evaluation |
| `sharpness.json` | CRPS, SD and coverage held out |
| `../p05_fb1_eval.log` etc. | Console logs of the long held-out evaluations |

## 8. Problems at a glance

| Problem | System (reference) | Hidden from the agent | Event log | Agents run by |
|---|---|---|---|---|
| P01 | 2-server help desk, overflow rule, capacity 8 | Rule and capacity (vague or wrong description) | Yes | Subagents |
| P02 | 3-agent call center, Premium first unless Standard has waited ≥ 5 min | Rule and service distribution | Yes | Subagents |
| P03 | Promotion at max(1, θ − 0.5·n_S), θ ~ U(3, 7) daily | θ and its queue term | Yes | Subagents |
| P03b | Daily cutoff θ ~ U(3, 7) | θ ("always 3 min" in the incorrect prompt) | Yes | Subagents |
| P03c | P03b at 1.25× load | Same | Yes | Subagents |
| P04 | + callbacks, reserved Agent 3, longer calls after long waits (M1–M4) | All four | Yes | Subagents |
| P05 | P04 + abandonment, slow Agent 3, Agent 2 break (M1–M7), load 0.80 | All seven | **No** | **Isolated processes** |

## 9. Design choices and changes from the plan

- **Calibrated null.** With fitted input models, a correct model failed about 13% of the time (E0). The engine therefore reruns the agent's own `fit()` on day-bootstraps. This requires `fit.py` from P02 onward.
- **Randomized rank PIT** in place of the ecdf PIT: it is exact for finite R and handles point masses.
- **Joint W₂ test** from P03c onward, in place of two univariate W₁ tests.
- **Full replay is no longer tested** (from §2.11 of the report). Deterministic replay drives the PIT to 0 or 1. Full replay remains only as a row in the importance table.
- **Isolation:**
  - P01–P04 agents were subagents of the coordinating session. Some wrote to the session scratchpad in P01–P02, which was fixed with a per-agent `tmp/` folder.
  - P05 agents are separate headless processes with no shared memory or tools.
- **Harness bug fixed (P03b):** refits did not receive `daily_cutoff.csv`.
- **Reference bug fixed (P05):** the remaining service of calls already running ignored M4 and M6.

## 10. Known open issues

- **Day-level dependence:** a daily θ makes PIT values within a day dependent. A day-block null is not yet implemented (see P03).
- **Refit null can be gamed:** a noisier `fit()` widens the null and makes passing easier (P05, feedback 1).
- **Importance with nothing rejected** gives Logic most of the weight for every model, the reference included. It must be read with the absolute W values.
- **Calibration with the remaining logic held at the truth** overstates the test's power. Agents refit the other parameters and compensate for a missing mechanism.
- **Not yet built:** localization within the logic (draft Levels 2–3), the equivalence certificate and the evidence-seeking agents (documents, customer).
- **Out-of-date documents:** EXPERIMENTS.md, the draft's "nothing has been run", and REPORT.md §3 "Takeaways" (P01 only).
