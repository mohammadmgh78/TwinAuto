# TwinAuto: Running Results Report

*Draft written as the paper's experiments section. Updated as experiments finish. Last update: 2026-11-11.*

## 1 Setup

**System (P01).** A two-server help desk with a time-varying Poisson arrival process (16 half-hour rates), lognormal service times (mean 1.6 min, CV 0.6) and capacity 8. It also has an overflow rule: Server 2 starts a job only when at least 3 customers are waiting. A trusted reference simulator plays the real system and generates a 30-day history (480 periods). Each period records the starting state, the arrival and service traces, and two outputs: Y1, the mean time in system, and Y2, the fraction of time Server 2 is busy. Input models are fitted on days 1–15. Tests use days 16–30 (T = 240).

**Tests.** We apply subtrace-conditional validation (Ghasemloo et al., 2026) over all 2² configurations: each input process is either fixed to its historical subtrace or simulated from its fitted model. Full replay fixes both. For each period we run R replications and compute the PIT of the observed output. We then measure the W₁ distance between the pooled PIT values and U(0,1), and apply Holm's correction across configurations. Attribution follows the extended paper's Sections 3.2–3.3: bootstrapped W₁ values with factors (Arrivals, Service, Logic), the anchor configuration at W = 0, and regression-tree importance. We use a randomized rank PIT, which is exactly uniform under a correct model for any R and handles outputs with point masses.

**Simulators tested.** The correct simulator, and four with a planted fault: overflow rule ignored, threshold 2 instead of 3, capacity 10 instead of 8, and service mean 10% too high.

## 2 Results

### 2.1 Estimated input models inflate false alarms

With the true input-model parameters, the tests are calibrated: false alarms of 2.7% (Y1) and 4.0% (Y2) over 150 histories. With parameters fitted on 15 days, a simulator with **correct logic** is rejected 13–14% of the time (Fig. 4). Mixing replications over bootstrapped parameter sets does not help. The cause is that one shared estimation error shifts all periods' PIT values together, making them dependent. A null distribution calibrated for this dependence reduces false alarms to 7.0% for both outputs (100 histories; Monte Carlo SE about 2%). Before Holm's correction, the configurations that simulate service remain liberal for Y1 (10–12%).

![Fig. 4](figures/fig4_false_alarms.png)

*Fig. 4. Family-wise false-alarm rate for a simulator with correct logic, by how input models are handled. Bars show 95% intervals.*

### 2.2 Fault signatures

Fig. 1 shows what a failure looks like. For the correct simulator, the real outputs fall at roughly uniform PIT values. With service times 10% too long, the simulator overpredicts time in system, so PIT values pile up low. With the overflow rule ignored, it underpredicts, and PIT values concentrate near 1.

![Fig. 1](figures/fig1_pit_histograms.png)

*Fig. 1. PIT values of the real Y1 across 240 periods, all inputs simulated. The dashed line is the expected count under a correct model.*

Fig. 2 gives W₁ for every simulator and configuration. Three patterns appear:
- **Rule faults:** every configuration is far above the 95th percentile of W₁ for a correct model (0.037), and full replay is worst. For a deterministic replay, any mismatch puts the PIT at 0 or 1, which drives W₁ towards its maximum of 0.5.
- **Input-model fault:** W₁ is high only where service is simulated, and returns to the correct-model level once service is fixed to history, as the framework predicts.
- **Rare-situation logic fault:** the capacity fault is visible only in full replay. In the stochastic configurations, the rare congested periods are diluted among ordinary ones.

![Fig. 2](figures/fig2_w_table.png)

*Fig. 2. W₁ distance between pooled PIT values and U(0,1). Bold: above the correct-model 95th percentile.*

### 2.3 Attribution

Regression-tree importance (Fig. 3) attributes the overflow-rule faults to logic (0.87 for both outputs) and the service fault to service (0.93 for Y1). It also assigns importance when nothing is wrong, because shares always sum to 1. The correct simulator's Y1 importance goes to logic (0.64), because its W₁ values sit above the W = 0 reference point. Its Y2 importance goes to arrivals (0.70), reflecting the estimation effect of §2.1. The capacity fault is attributed mainly to service (Y1) and arrivals (Y2), not logic. Reporting each simulator's largest W₁ beside the shares separates real faults (W₁ = 0.13–0.49) from the correct simulator (0.05).

![Fig. 3](figures/fig3_importance.png)

*Fig. 3. Regression-tree importance shares over 4 configurations plus the reference point, with B = 100 bootstrap draws each. Right: the largest W₁ across configurations.*

### 2.4 Pilot: agents building P01 with and without validation feedback (run 1)

**Design.** Six self-contained folders, crossing description quality with feedback. Each folder holds only the prompt and days 1–15 of history: period states, arrival and service traces, outputs, and the event log.
- **Description quality:** clear (overflow rule stated), vague ("Server 2 helps when busy"), or incomplete and wrong (rule omitted, capacity stated as 10).
- **Feedback:** none, or validation from outside the folder each round (W₁, Holm p-values and importance scores on days 1–15).

One agent ran per folder, for up to 5 rounds. The no-feedback agents received a neutral "review and improve" prompt each round instead. The final models were evaluated on held-out days 16–30, by full replay and by rule probes.

**Results.**

| Description | Feedback | Rounds | Overflow rule | Capacity 8 | Exact replay (held-out) | Held-out min Holm p |
|---|---|---|---|---|---|---|
| Clear | Yes | 2 (no change after feedback) | ✓ | ✓ | 100% | 0.010 |
| Clear | No | 2 (no change) | ✓ | ✓ | 100% | 0.010 |
| Vague | Yes | 2 (no change after feedback) | ✓ | ✓ | 100% | 0.010 |
| Vague | No | 2 (no change) | ✓ | ✓ | 100% | 0.009 |
| Wrong | Yes | 2 (no change after feedback) | ✓ | ✓ | 100% | 0.010 |
| Wrong | No | 2 (no change) | ✓ | ✓ | 100% | 0.010 |

1. **Every agent built the correct model in round 1, whatever the description.** The agents with the vague or wrong description inferred the overflow rule and the capacity of 8 directly from the event log ("all 114 balks occurred with exactly 8 in the system"; "all 1,071 Server 2 starts had 3 or more waiting"), overriding the stated capacity of 10. Each then checked its model by exact replay of the recorded traces. With an event log and full traces available, P01 leaves no room for feedback to help.
2. **The feedback agents read importance correctly.** All three noted that the large Logic shares divide a very small misalignment (all W₁ ≤ 0.034, all Holm p ≥ 0.235), and they did not change correct code.
3. **Correct models fail held-out validation.** On days 16–30, all six correct models are rejected in the all-simulated configuration for y1 (W₁ = 0.056, Holm p ≈ 0.01, mean PIT 0.556). The days 16–30 were busier than days 1–15. This is the estimated-input-model effect of §2.1, now with agent-fitted inputs. The calibrated null of §2.1 cannot be applied yet, because the agents' input-model fitting sits inside their code.
4. **Isolation:** each agent reported reading only files inside its folder. No agent file refers to paths outside its folder. This is self-reported and checked by file search, not enforced.

**Implication for the design.** P01 with full event logs is too easy to separate the arms. The next pilot needs either less observable data (for example, no event log, or traces held only by the validation team) or a system whose rules are not identifiable from the logs.

### 2.5 Pilot 2: a harder system with a logic error and an input-model error (P02, run 1)

**System.** A call center with 3 agents and two classes, Premium and Standard. Premium goes first, unless a Standard customer has waited 5 minutes or more. Service is lognormal (mean 3 min, CV 0.5). There are 3 input processes, giving 8 configurations. Before any agents, a check confirmed exact replay. With planted errors, the importance scores flagged the logic error (Logic 0.79 for y1) and the service error (Service 0.48 for y1, a weak signal: W₁ ≤ 0.068).

**Descriptions given to agents.**
- **Correct:** the full rule and a lognormal service time.
- **Vague:** "Premium generally first, Standard not left waiting too long"; "durations around 3 min".
- **Incorrect:** strict priority, and exponential service with mean 3.

The same 3 × 2 design and folders as in §2.4 (with the event log), plus a required `fit.py`.

**Results (held-out days 16–30).**

| Description | Feedback | Aging rule | Service CV (true 0.5) | Exact replay | Min Holm p (calibrated null) |
|---|---|---|---|---|---|
| Correct | Yes | ✓ | 0.497 | 100% | 0.19 |
| Correct | No | ✓ | 0.497 | 100% | 0.40 |
| Vague | Yes | ✓ | 0.497 | 100% | 0.19 |
| Vague | No | ✓ | 0.497 | 100% | 0.19 |
| Incorrect | Yes | ✓ | 0.497 | 100% | 0.19 |
| Incorrect | No | ✓ | 0.497 | 100% | 0.40 |

1. **Every agent again recovered the true system in round 1, and overrode the incorrect description on both points.**
   - **Aging rule:** they reconstructed the queue at each of the 1,026 decisions where both classes were waiting, and found a clean cut-off: Standard was chosen only after waits of at least 5.008 min, Premium only when Standard waits were at most 4.990 min.
   - **Service:** they rejected the exponential (KS p ≈ 0, observed CV 0.5).

   Two agents estimate the threshold inside `fit()`. The experimenter stopped all runs after round 1 because the models were already correct.
2. **The calibrated null works with agent-written fitting.** Our validation reran each agent's own `fit()` on 20 day-bootstrap resamples. With that, all six correct models **pass** held-out certification (min Holm p 0.19–0.40). In P01, without it, all six were falsely rejected.
3. **Isolation gap.** Several agents in both pilots wrote temporary scripts to the session's scratchpad folder, which is outside their folders, because subagents inherit it as their temporary directory. The scripts read only their own folders' data. Future runs need a per-agent temporary folder, or separately isolated agent processes.

**Implication.** With a complete event log, agents recover even a threshold rule and a misstated input distribution by analyzing the data themselves. To test whether importance scores guide repair, the logic must not be fully identifiable from the logs. Options include partial logs, rules that depend on unlogged state, or traces held only by the validator.

### 2.6 Pilot 3: a rule hidden in the logic (P03, run 1)

**System.** The same call center as P02, with a different promotion rule: a Standard customer goes ahead of Premium once their wait reaches max(1, θ − 0.5 × number of Standard waiting). Here θ ~ Uniform(3, 7) is set each morning and never recorded. The same 3 × 2 design was used, with the event log available and a per-agent `tmp/` folder. In the pre-check, all three wrong-logic variants were caught (strict, fixed 5 min, no queue term). An exponential-service error was detected only weakly and was **misattributed to Logic**.

**Results.** The probes have true values (1, 0, 1, 0.5). "Held-out" uses days 16–30.

| Description | Feedback | Mechanism built | Probes | Rule ✓ | Rounds | Held-out min Holm p | Held-out replay p (y1) |
|---|---|---|---|---|---|---|---|
| Correct | Yes | True rule, θ ~ U(3,7) | 1, 0, 1, 0.51 | ✓ | 1 | 0.014 | 0.003 |
| Correct | No | True rule, θ ~ U(3,7) | 1, 0, 1, 0.51 | ✓ | 1 | 0.028 | 0.003 |
| Vague | Yes | Personal max wait per Standard customer, N(3.74, 1.31) | 0.88, 0.05, 0.60, 0.50 | ✗ | 2 | 0.27 | 0.017 |
| Vague | No | Daily threshold + 0.5 × queue, θ ~ N(5.16, 1.10) | 1.0, 0.01, 0.99, 0.41 | ✓ | 1 | 0.23 | 0.007 |
| Incorrect | Yes | Daily threshold + 0.51 × queue, θ ~ N(5.16, 1.10) | 1.0, 0.01, 0.99, 0.41 | ✓ | 1 | 0.21 | 0.31 |
| Incorrect | No | Personal max wait, N(3.74, 1.31) | 1.0, 0.09, 0.77, 0.73 | ✗ | 2 | 0.10 | 0.95 |

All six models use lognormal service, so all four agents overrode the exponential claim.

1. **The hidden rule was harder, and agents split.** Two of the four agents with a vague or incorrect description reconstructed the true structure: a daily threshold plus about 0.5 × the Standard queue. They fitted θ as Normal rather than Uniform. The other two built a **different mechanism**, a personal maximum wait for each Standard customer. It reproduces the observed decision frequencies but not the queue dependence.
2. **Validation cannot tell the wrong mechanism from the right one.** On the repair data, both wrong-mechanism models passed every test, and their importance pattern (Logic ≈ 0.7) matched that of correct models. Importance gave Logic 0.62–0.86 for every model, correct or not, so in P03 it carried no discriminating signal.
3. **First feedback-driven repair, toward the wrong target.** The vague / feedback agent used the weak full-replay signal (p = 0.077, y1) to find and fix a real bias in its hot-start handling. It never questioned the mechanism itself.
4. **Held-out certification is unreliable here, and it favours the wrong models.** The two true-rule models are **rejected** (full replay p = 0.003), while the personal-threshold model passes (p = 0.95). The likely cause: θ is shared by the 16 periods of a day, so PIT values within a day are dependent, which breaks the independence assumption of the tests. With 15 days, the statistic behaves like about 15 independent blocks rather than 240, so a correct model fails too often. **A day-block null is needed before any certificate is trusted on this system.**
5. **Isolation held.** All agents used their own `tmp/` folders. No new files appeared in the session scratchpad.

**Follow-up: why correct-rule agents scored worse than the reference on full replay (y1: 0.056 vs 0.026).**
- **Not an implementation difference.** With θ fixed at 3.5, 5.0 or 6.5, the agent's simulator and the reference give identical outputs in all 240 held-out periods. Both reproduce history exactly when given each day's true θ, and with the same seed they give identical W₁.
- **Monte Carlo noise.** The full-replay W₁ of a *correct* model varies widely across seeds: 0.012–0.047 for y1 over 6 seeds, with 0.056 at the evaluation seed. The refitted parameter ensemble is not the cause (identical with and without it).
- **Why so noisy:** the only randomness in full replay is θ, and θ is shared within a day. The 240 PIT values therefore behave like about 15 independent blocks, so W₁ from a single run is unreliable.
- **Consequence:** in P03, single-run W₁ values, including the low values of the wrong-mechanism models, should not be compared directly. Comparisons need several seeds (or more replications) and a day-block null.

**Implication.** P03 gives the first setting where agents produce plausible but wrong logic. It is also the first where the current tests cannot see the difference, and where certification as implemented gives the opposite answer. Both point to method work: a block-dependence-aware null, and attribution that can tell logic *variants* apart, not just "logic vs inputs".

### 2.7 P03b: daily cutoff only, correct vs incorrect prompt (run 1)

**System.** As P03, but without the queue term: a Standard customer goes ahead of Premium once it has waited θ_day minutes, where θ_day ~ Uniform(3, 7) is set daily and never recorded in the history.
- **Correct prompt:** describes the daily cutoff and gives the 15 daily values (`data/daily_cutoff.csv`); the agent chooses and fits the distribution.
- **Incorrect prompt:** "the cutoff is always 3 minutes", with no cutoff data.

Both prompts describe service correctly and include the event log. The design is 2 prompts × feedback / no feedback, one agent each. Held-out validation averages 5 seeds; feedback would have averaged 3.

**What the agents built (all in round 1, then stopped):**

| Prompt | Feedback | Cutoff model | Probe error (max abs, vs. truth) |
|---|---|---|---|
| Correct | Yes | Uniform fitted to the 15 values, about (2.8, 7.0), **narrowed per period using the start state** | 0.18 (artefact: the probe's synthetic start state implies constraints) |
| Correct | No | Uniform fitted to the 15 values, (2.76, 6.98) | 0.07 |
| Incorrect | Yes | **Overrode "3 minutes"** from the event log: interval-censored per-day cutoffs, Uniform(2.75, 6.64) | 0.10 (upper bound too low) |
| Incorrect | No | **Overrode "3 minutes"** the same way: Uniform(2.88, 6.62) | 0.10 |

**Held-out results** ([Fig. P3b-A](figures/figP3bA_heldout_w.png), [Fig. P3b-B](figures/figP3bB_heldout_importance.png)):
- **Every agent's W₁ is close to the true reference's.** Mean W₁ over seeds is 0.011–0.039 for all agent simulators, against 0.014–0.034 for the reference, and the seed ranges overlap.
- **The incorrect-prompt models are slightly worse on y2:** full replay 0.043 and 0.039, against 0.023 for the reference. Their cutoff upper bound (6.6) is too low for days with θ near 7. The ranges overlap, so this is weak evidence.
- **Importance shares look alike for all five simulators,** reference included, with Logic largest. Here they reflect the problem's structure, not errors.

**Harness bug found and fixed.** When rerunning an agent's `fit()` on resampled days, validation did not write `daily_cutoff.csv` into the resample. The correct / no-feedback agent's `fit()` then fell back to a fixed 5-minute cutoff, which inflated its full-replay W₁ to 0.066 (0.044–0.076 over seeds). Its own model, with its own parameters, matches the reference exactly given the true cutoff (480 of 480 periods). After the fix, its W₁ is in line with the reference. Results above are from the fixed harness.

**Takeaway.** With an event log, even a cutoff that varies by day and is misstated in the prompt was recovered, to within estimation error, by all agents. Without feedback, they did not need it.

### 2.8 P03b: incorrect prompt, agent told to implement it as stated (strict1)

**Setup.** Same incorrect prompt ("always 3 minutes"), with one added rule: implement the description exactly; use the data only for arrival rates and call durations; do not infer or test the routing rule or cutoff. Two agents (feedback / no feedback); both built the stated rule in round 1. The rule cannot change under this instruction, so round 1 is final.

**Simulators.** Both agents built the 3-minute rule. Rule probes show that a Standard customer who has waited more than 3 minutes is always served first; under the true rule that happens with probability 0.375–0.75. Service is correct (lognormal, mean 2.98, CV 0.50). In full replay, 66% of the 240 periods match exactly.

**Held-out results** (Fig. P3b-A, bottom two rows; 5 seeds):
- **Full replay (HHH) gives a clear rejection:** W₁ 0.145–0.166, against 0.016–0.023 for the reference.
- **y2 is elevated in every configuration** (0.059–0.078).
- **y1 is elevated only in HHS** (0.061–0.064). In the other configurations, simulated arrivals hide the error.
- The two agents are indistinguishable; feedback had nothing to act on.

**Importance** (Fig. P3b-B):
- The **logic share for the wrong simulators is lower** (y1 0.21, y2 0.42) **than for the correct ones** (0.55–0.9). The tree spreads the misalignment over all four factors, because the error is present in nearly every configuration.
- **So the importance shares do not on their own point to logic here.** The W₁ pattern does: largest at full replay, and present for every input combination.
- **Interpretation:** the shares need to be read with the size of W₁. For example, logic is implicated when the full-replay W₁ is far above the null, whatever the shares say.

### 2.9 P03b: incorrect prompt + feedback, agent told to repair until no test rejects (adapt1)

**Prompt.**
- **Round 1:** build exactly as described ("always 3 minutes"), without testing the rule against the data.
- **After each round:** any Holm rejection means the model must be fixed. Rank the importance scores and examine the top source first (an input model, or the logic, including rules stated in the description). A large full-replay W₁ points to logic whatever the scores say. All the data may then be used. Iterate until no test rejects, then end with FINAL.

**Trajectory** (Fig. P3b-C, days 1–15):

| Round | Full-replay W₁ (y1, y2) | Rejections | Importance share for Logic (y1, y2) |
|---|---|---|---|
| 1, as described | 0.12, 0.15 | full replay only | 0.14, 0.21 |
| 2, after feedback | 0.035, 0.028 | none | 0.69, 0.60 |

- **The agent's round-2 change:** because full replay rejected, it examined the logic. From the event log it found the rule has the stated form but the cutoff varies by day. It fitted Uniform(2.75, 6.64), against the truth U(3, 7).
- **Its own check:** with each day's true cutoff plugged in, deterministic replay reproduces all 480 outputs.
- **What was kept from the description:** arrival and service models were unchanged.
- **Stopping:** FINAL after round 2.

**Held-out** (Fig. P3b-A/B, bottom row; 5 seeds):
- **W₁ is 0.015–0.044**, in line with the run-1 incorrect-prompt agents and close to the reference. Full replay is 0.032 for y1 and 0.044 for y2 (reference 0.016, 0.023), and no Holm test rejects.
- **The importance pattern matches the reference** (Logic 0.71 for y1, 0.88 for y2).
- **Rule probes:** promotion probabilities are 0.43, 0.47 and 0.85, against true values of 0.375, 0.375 and 0.75. The slightly low fitted upper bound (6.64) makes promotion a little too likely.

**Takeaway.**
- With the stick-to-description prompt (§2.8), a wrong description yields a wrong simulator, and validation rejects it.
- With the repair instruction, validation feedback alone led the agent to the right correction in one round.
- **The full-replay test was the trigger.** The round-1 importance shares ranked arrivals first, so an agent following the shares alone would have examined the wrong part first.

### 2.10 P03c: busier system, joint bivariate test

**Changes from P03b.**
- **Joint test** (`engine/joint.py`, ported from the NRL bivariate notebook):
  - per configuration, the Rosenblatt PIT (y1, then y2 given y1) from a bivariate Gaussian KDE;
  - W₂ from the pooled PIT pairs to Uniform([0,1]²), by Hungarian matching to a T-point Halton reference;
  - null from the model's own replications: leave-one-out, or against the other refit members when fit.py exists;
  - Holm over all 8 configurations; bootstrap-W₂ DoE with the anchor row at W = 0.
  - Robustness deviations only: a NaN output becomes an atom at −1, and a singular KDE covariance falls back to a diagonal one.
  - The joint W₂ is never near 0. A correct model gives about 0.08–0.12, and full replay about 0.25, because PIT pairs are partly discrete.
- **Load 1.25 × P03b** (`engine/calibrate_p03c.py`, true input models):

| Load | True rule rejected | "Always 3 min" rejected |
|---|---|---|
| 1.00 (P03b) | 0/8 | about 4/8, borderline |
| 1.12 | 1/8 | 8/8 |
| **1.25** | **0/8** | **8/8** |

At load 1.25 the cutoff promotes a Standard customer 6.1 times per period, against 1.1 at load 1.00. History: seed 2030; Premium mean wait 5.7, Standard 2.9.

**Agents (incorrect prompt, "always 3 minutes"):**
- **No feedback, implement as stated (strict1):** fixed 3-minute rule.
- **Feedback, repair until no test rejects (adapt1):**
  - Round 1, as described: rejected in 8/8 configurations (W₂ 0.21–0.49 vs null 95% 0.10–0.41), with Logic the top importance (0.53).
  - Round 2: it examined the logic. From the event log it found a cutoff that varies by day and fitted Uniform(2.96, 6.95), against the truth U(3, 7). With each day's cutoff, its replay reproduces all outputs exactly. It passed 8/8 and ended with FINAL.
  - Before the first review it compared full replay against the recorded outputs, against the rule in TASK.md. It reported this itself and said it did not act on it.

**Held-out** (Fig. P3c-A/B, 5 seeds):

| Simulator | Configurations rejected | W₂ (stochastic configs) | W₂ full replay | Logic importance |
|---|---|---|---|---|
| Reference (true rule) | 0/8 | 0.076–0.092 | 0.251 | 0.28 |
| Incorrect, no feedback | **8/8** (Holm p = 0.008, the minimum) | 0.222–0.266 | 0.467 | **0.59** |
| Incorrect + feedback | 0/8 | 0.075–0.093 | 0.247 | 0.28 |

**Takeaway.**
- In a system where the rule matters (busier), the joint test separates the wrong description cleanly: every configuration rejects, and Logic is the top importance.
- With feedback, the agent repaired the model in one round, and held-out it is indistinguishable from the true rule.
- Unlike P03b (§2.9), the importance scores alone pointed to logic here.

### 2.11 Recomputed without full replay (P03b and P03c, joint test)

**Changes.**
- **Full replay (HHH) is no longer run or tested.** Holm covers the 7 configurations with at least one simulated input.
- **HHH enters only the importance table**, as the reference row (real logic, W = 0).
- All P03b and P03c simulators were re-evaluated with the joint bivariate test: held-out with 5 seeds, and the feedback agents' rounds with 3 seeds. The earlier result files are kept as `*_v1.*`.
- **Agent step logs:** `results/agent_runs/<run>/agent_steps.md`, indexed in `AGENT_STEPS_INDEX.md`. Each log records the actions, the agent's own one-line purpose for each command, and the messages in and out. No code is copied. The model's internal reasoning is not stored in the transcripts.

**Held-out results** (Fig. P3c-A/B, P3b-A/B):

| Problem | Simulator | Rejected (of 7) | W₂ | 95% null |
|---|---|---|---|---|
| P03c | Reference | 0 | 0.076–0.092 | about 0.10–0.11 |
| P03c | Incorrect, no feedback (implements 3 min) | **7** | 0.222–0.266 | about 0.10–0.11 |
| P03c | Incorrect + feedback (repairs) | 0 | 0.075–0.093 | about 0.10–0.11 |
| P03b | Reference, the correct-prompt agents, run-1 incorrect agents, repair agent | 0 | 0.087–0.116 | about 0.13–0.14 |
| P03b | Incorrect, strict (implements 3 min), feedback / no feedback | 1 / 2 | 0.129–0.159 | about 0.13–0.14 |

**Feedback agent's rounds** (Fig. P3c-C, P3b-C):
- **P03c:** round 1 rejected 7/7; round 2 passed 7/7.
- **P03b:** round 1 rejected 1/7; round 2 passed 7/7.

**Importance with the reference row only.** Logic gets 0.92–0.99 for every simulator, including the true-rule reference. The reference row is the only row with Logic = 1 and the only all-historical row. Every other row sits at the W₂ floor (about 0.08–0.15), not at 0. So the first split always isolates the reference row through Logic. In this form the importance scores do not distinguish a correct simulator from a wrong one.

### 2.12 P04: four hidden mechanisms, incorrect prompt with and without feedback

**Design.**
- **System:** the P03 call centre (load 0.78) with four mechanisms that are not in the description:
  - **M1:** a daily cutoff θ ~ U(3, 7) min.
  - **M2:** hidden callbacks. 30% of Standard customers who wait call back; they get Premium priority but are recorded as 'S'.
  - **M3:** Agent 3 is reserved for Premium customers and callbacks in periods 3–5 and 10–12.
  - **M4:** a call that started after a wait of more than 5 min lasts 1.3× longer.
- **Prompt:** the incorrect description (fixed 3-min cutoff), plus the caveat "description may be inaccurate; data are the ground truth".
- **Arms:** feedback (joint test with 7 configurations, Holm p, importance; "iterate until no test is rejected") versus no feedback ("review; FINAL when confident"). 3 replicates per arm, with the same data (days 1–15) in every folder.
- **Calibration** (true input models, raw p, rejections of 7): true 0; described 7; cutoff only 7; no callbacks 4; no reserve 5; no long-wait 1. M4 is barely detectable on its own.

**What the agents recovered** (from their reports and step logs, `agent_steps.md`):

| Run | M1 daily cutoff | M2 callbacks | M3 reserve | M4 long-wait | Rounds |
|---|---|---|---|---|---|
| Feedback rep 1 | approximated (random choice) | approximated | approximated | no | 1 (passed) |
| Feedback rep 2 | approximated (random choice) | approximated | approximated | no | 1 (passed) |
| Feedback rep 3 | yes | yes | yes | no | 1 (passed) |
| No feedback rep 1 | yes | yes (30%) | yes (periods 3–5, 10–12) | no | 1 |
| No feedback rep 2 | as a noisy rule | no | partly (Agent 3 refuses some S) | yes (threshold about 5.5) | 2 |
| No feedback rep 3 | yes | yes (30%) | yes (periods 3–5, 10–12) | no | 1 |

**Held-out results** (5 seeds, joint test, Fig. P4-A/B): **every simulator passes all 7 configurations.**

| Simulator | Rejected (of 7) | W₂ | Smallest Holm p |
|---|---|---|---|
| Reference (true mechanisms) | 0 | 0.097–0.120 | 0.25 |
| Feedback reps 1 / 2 / 3 | 0 / 0 / 0 | 0.096–0.127 | 1.00 / 0.06 / 0.22 |
| No feedback reps 1 / 2 / 3 | 0 / 0 / 0 | 0.097–0.126 | 0.43 / 0.87 / 0.35 |

**Reading.**
- **Feedback gave no measurable advantage in P04.** The event log (per-customer arrive/start/end with agent ids) lets a careful agent reverse-engineer M1–M3 without any feedback. Two of the three no-feedback agents did so exactly.
- **Agents that only approximated the mechanisms still pass.** At this load and with T = 240 periods, the joint test cannot distinguish them from the truth. This is a power and sharpness limit, not a leakage effect.
- **Every feedback agent passed in round 1, so the feedback loop never ran.** The feedback did not make them dig further: "no test rejected" is the stopping rule, and it was met at once.
- **Importance with nothing rejected is uninformative.** All rows look like the reference (Logic about 0.53), except feedback rep 2 (Logic 0.87). That rep also has the highest W₂ in configuration SHH (Holm p 0.06) and is the closest to failing.

**Implications for the design.**
1. **To show a feedback advantage, the history must not reveal the mechanisms.** Release only per-period aggregates (y1, y2, counts) or drop the agent id and customer id from the event log.
2. **Or the mechanisms must matter more** (higher load, larger M4 effect) so that approximations fail.
3. **Report sharpness alongside the test** (for example interval width or CRPS against the reference), since a pass alone does not separate exact from approximate models.

**Cost note:** no-feedback rep 2's `fit()` takes about 105 s, against about 1 s for the others. The held-out evaluation refits it about 100 times, so it took about 5 h. Evaluation cost grows with the agent's fitting code.

**Isolation caveat (found after the run).** The P04 agents (and all earlier agents) were subagents of the coordinating session. They received the project's auto-memory line, which describes the study as agent-written digital twins guided by subtrace-conditional validation, and they started in the project folder. The transcripts show no agent reading outside its folder, but the framing was in their context. P05 fixes this.

### 2.13 P05: seven hidden mechanisms, no event log, isolated agents

**Design.**
- **System:** P04's four mechanisms plus three more:
  - **M1:** daily cutoff θ ~ U(3, 7).
  - **M2:** 30% of Standard customers are hidden callbacks with Premium priority.
  - **M3:** Agent 3 is reserved for Premium customers and callbacks in periods 3–5 and 10–12.
  - **M4:** calls after a wait of more than 3 min last 1.5× longer.
  - **M5:** non-callback Standard customers hang up after an Exp(8 min) patience.
  - **M6:** Agent 3's calls last 1.5× longer.
  - **M7:** Agent 2 takes no new calls in periods 5–6.

  Load 0.80: Premium mean wait about 13 min; 24% of Standard customers hang up.
- **Data given to the agents:** `history.jsonl` only (per-period arrivals, service durations in start order, start state, y1, y2). There is **no event log**.
- **Prompt and arms:** the incorrect description as in P04 (fixed 3-min cutoff, "nobody hangs up"), plus the caveat. Feedback versus no feedback, 3 replicates each, up to 8 rounds.
- **Isolated agents** (`engine/isolated_agent.py`, `engine/agent_loop.py`):
  - Each agent is a separate headless Claude Code process (Opus 5.5), started in its own folder with a clean environment, so it gets no project memory or CLAUDE.md.
  - No MCP servers, web, skills or subagents, and no tools that reach other sessions.
  - Full stream transcripts are kept for each round.
  - A check of every tool call found no paths outside the agent's own folder.
- **Calibration** (true input models, load 0.80, rejections of 7):

  | Variant | Rejected (of 7) |
  |---|---|
  | True model | 0 |
  | Described model | 7 |
  | No M1, no M2, no M3, no M5 | 7 each |
  | No M7 | 6 |
  | No M4, no M6 | 4 each |
  | M1–M4 only | 4 |

  Two fixes were needed during calibration:
  - M4, M6 and M7 were too weak at first and were strengthened.
  - A bug in the reference simulator was fixed: the remaining time of calls already in progress ignored M4 and M6, which made the true model fail 3–4 tests on its own.

**What the agents recovered** (from their reports):

| Run | M1 daily cutoff | M2 callbacks | M3 reserve | M4 long-wait | M5 hang-ups | M6 slow Agent 3 | M7 break | Rounds |
|---|---|---|---|---|---|---|---|---|
| Feedback 1 | no (3, then estimated 3.5) | no | partial (Agent 3 gives Premium strict priority all day) | no | yes | yes (about 1.6×) | yes | 2, then FINAL |
| Feedback 2 | no (3) | partial (call-backs without priority) | no | yes (1.7×) | yes | no | yes | 1 (passed), FINAL |
| Feedback 3 | no (3.5) | no | partial (a reservation scheme) | yes (1.4×) | yes | yes (1.5×) | yes | 1 (passed), FINAL |
| No feedback 1 | partial (a cutoff of about 10 that depends on the queue) | no | no | yes | yes | no | yes | 2 |
| No feedback 2 | no (3) | partial (call-backs without priority) | no | yes | yes | yes (1.4×) | yes | 3 |
| No feedback 3 | **yes** (varies by day, 3.4–7.8) | no | no | yes (1.5×) | yes | yes (1.5×) | yes | 3 |

- Every agent found the hang-ups and the break.
- Most found the long-wait effect and the slow Agent 3.
- None recovered the callbacks' priority or the peak-period reserve exactly. The per-period records hide them.

**Held-out results** (days 16–30, 5 seeds; Fig. P5-A/B) and **sharpness** (`engine/sharpness.py`; R = 100, own parameters, mean over the 7 configurations):

| Simulator | Rejected (of 7) | Smallest Holm p | CRPS y1 / y2 | Predictive SD y1 / y2 | 90% coverage y1 / y2 |
|---|---|---|---|---|---|
| Reference | 0 | 0.42 | 1.03 / 1.02 | 1.82 / 1.72 | 0.89 / 0.89 |
| Feedback 1 | 0 | 0.76 | 1.29 / 1.33 | 1.65 / 1.71 | 0.80 / 0.81 |
| Feedback 2 | 0 | 0.12 | 1.17 / 1.17 | 1.93 / 1.72 | 0.87 / 0.88 |
| Feedback 3 | 0 | 0.98 | 1.06 / 1.02 | 1.57 / 1.52 | 0.85 / 0.86 |
| No feedback 1 | 0 | 0.34 | 1.10 / 1.19 | 2.08 / 1.53 | 0.90 / 0.83 |
| No feedback 2 | 0 | 0.71 | 1.16 / 1.08 | 1.77 / 2.12 | 0.88 / 0.93 |
| No feedback 3 | **7** | 0.01 | 1.03 / 1.02 | 1.88 / 1.73 | 0.88 / 0.88 |

**Reading.**
- **Pass rate: feedback 3/3, no feedback 2/3.** This is the first problem where a no-feedback agent fails on held-out data. With 3 replicates per arm the difference is not significant.
- **Feedback 2 and 3 passed in round 1, so the feedback loop barely ran.** Feedback 1 was rejected in 1 configuration (Holm p 0.035). It then moved its cutoff estimate into `fit()`, so the cutoff is re-estimated on every refit. That widened its null (95% thresholds rose from about 0.10 to about 0.12) and the rejection disappeared. Accuracy did not improve: it ends with the worst CRPS. **Passing by widening the null is a way to satisfy the test without better logic.** The refit-based null rewards fits that vary more.
- **No feedback 3 is the most faithful structurally,** with the daily-varying cutoff and the M4, M6 and M7 multipliers. It matches the reference on CRPS (1.03 / 1.02), yet it is rejected in all 7 configurations (W₂ 0.126–0.139 against 95% thresholds of 0.107–0.124). Its dispatch rule ("longest-waiting caller first, whatever the class") and its event-driven pickup are wrong. A pass/fail test and a score like CRPS rank simulators differently.
- **Approximations still pass.** Five of six simulators pass without M2 or M3, although calibration showed that removing either alone (with everything else true and the inputs fixed) is rejected 7/7. **The agents compensate:** hang-up, call-back and priority parameters fitted to the data absorb the missing mechanism. Calibration with the remaining logic held at the truth overstates the test's power against agents that refit everything.
- **Importance scores** are Logic 0.71–0.88 for every simulator, including the reference (0.81). With nothing rejected they do not separate anything, as in P04.

**Implications.**
1. **The feedback advantage is weak** when a capable agent can approximate the system from per-period data. The test's stopping rule ("no rejection") is reached early.
2. **Report CRPS or sharpness against the reference with every pass/fail result.** Consider a feedback signal that includes it, so agents are pushed toward accuracy and not only toward calibration.
3. **The refit null can be gamed by making `fit()` noisier.** Options: cap or penalize the refit spread, or compare the null width with the reference's.
4. **Calibrate against compensating models,** not only true-minus-one-mechanism. For example, refit the remaining parameters when a mechanism is removed.

## 3 Takeaways so far

1. **Estimated input models are a first-order issue** for validation-driven repair: uncorrected, about 1 in 8 correct programs is flagged. A calibrated null mostly fixes this.
2. **Large logic faults are easy to detect, but the configuration pattern does not localize them**, since every configuration fails. This motivates localization *within* the logic.
3. **Rare-situation logic faults escape the stochastic configurations** and are caught only by full replay. A repair loop gated on stochastic tests alone would pass them.
4. **Importance shares need absolute W₁ beside them** to separate "faulty" from "fine".

**Limitations:** one problem, one history for the attribution, faults planted by hand, and R = 40–100.
