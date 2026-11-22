# TwinAuto experiments, level by level

*Summary of the pilots in [REPORT.md](REPORT.md) (§2.1–2.12). Status as of 2026-11-14.*

## Common setup (all levels)

- **Real system:** a trusted reference simulator in `problems/<P>/reference/sim.py`. It generates a 30-day history of 16 half-hour periods per day.
- **Data split:** days 1–15 go to the agent (repair data); days 16–30 are held out for certification.
- **Agent task:** build `sim/fit.py` (input models) and `sim/simulator.py` (`simulate_period`) in an isolated folder under `C:/TwinAutoRuns`. The engine decides which inputs are fixed to history.
- **Arms:** description quality (correct / vague / incorrect) × validation feedback (yes / no). No-feedback agents get a neutral "review and improve" prompt instead.
- **Validation (engine/):** subtrace configurations, PIT, W₁ (univariate) or W₂ (joint), Holm, regression-tree importance. The agent's own `fit()` is rerun on day-bootstrap resamples to calibrate the null.
- **Final check (ours only):** held-out days 16–30, rule probes and exact replay.

---

## Level 0: Harness check (E0, P01)

- **Goal:** confirm the tests behave correctly before any agent is involved.
- **What was done:** ran the reference simulator and four planted faults: overflow rule ignored, threshold 2 instead of 3, capacity 10 instead of 8, service mean +10%.
- **Result:**
  - The tests are calibrated with the true input models.
  - With fitted input models, a correct model is rejected 13–14% of the time. A calibrated null reduces this to about 7%.
  - Each fault leaves a distinct W₁ pattern.
  - The capacity fault is visible only in full replay.

## Level 1: P01, help desk

- **System:** 2 servers, capacity 8. Server 2 starts only when 3 or more customers are waiting (overflow rule).
- **Hidden part:** none if the description is clear. The vague description says "Server 2 helps when busy". The wrong one omits the rule and states capacity 10.
- **Data given:** traces, outputs and the full event log.
- **Arms:** 3 descriptions × feedback / no feedback, 6 agents.
- **Outcome:**
  - All 6 agents built the correct model in round 1, reading the rule and the capacity off the event log.
  - Feedback had nothing to fix.
  - Held-out, the correct models were falsely rejected (estimated-input effect), because no calibrated null was used yet.

## Level 2: P02, call center with an aging rule

- **System:** 3 agents, Premium and Standard classes. Premium is served first unless a Standard customer has waited 5 minutes or more. Lognormal service.
- **Wrong description:** strict priority and exponential service.
- **Data given:** as P01, plus a required `fit.py`.
- **Arms:** 3 × 2, 6 agents.
- **Outcome:**
  - All agents recovered the 5-minute cutoff and the lognormal service from the log in round 1.
  - With the calibrated null, all 6 models pass held-out.

## Level 3: P03, rule hidden in the logic

- **System:** as P02, but a Standard customer is promoted once their wait reaches max(1, θ − 0.5 × number of Standard waiting). θ ~ U(3, 7) is drawn each day and never recorded.
- **Arms:** 3 × 2, 6 agents, with a per-agent `tmp/` folder.
- **Outcome:**
  - Two agents built a plausible but wrong mechanism (a personal maximum wait for each customer).
  - Validation could not separate it from the true rule, and held-out it even favoured the wrong model.
  - Cause: θ is shared within a day, so PIT values within a day are dependent (about 15 independent blocks, not 240).
  - A day-block null is needed.

## Level 4: P03b, daily cutoff only

- **System:** a Standard customer is promoted after waiting θ_day, with θ_day ~ U(3, 7). There is no queue term.
- **Prompts:**
  - **Correct:** gives the 15 daily cutoffs.
  - **Incorrect:** "always 3 minutes".
- **Three variants:**
  - **run1:** free use of the data. All agents, including those with the incorrect prompt, recovered the daily cutoff.
  - **strict1:** "implement exactly as described". Both agents built the 3-minute rule. Full replay rejects it clearly.
  - **adapt1:** build as described first, then repair until no test rejects. The round-1 rejection led the agent to the daily cutoff, fitted U(2.75, 6.64), and it passed in round 2.
- **Lesson:**
  - Feedback matters only when the agent starts from the wrong description.
  - Full replay, not the importance shares, triggered the repair.

## Level 5: P03c, busier system with the joint test

- **System:** P03b at 1.25× load, so the cutoff matters more.
- **Test:** joint bivariate test (Rosenblatt PIT → W₂), Holm over 7 configurations. Full replay is used only in the importance table.
- **Arms:** incorrect prompt, strict (no feedback) and adapt (feedback).
- **Outcome:**
  - The strict model is rejected in 7 of 7 configurations, with Logic as the top importance.
  - The adapt agent repaired the model in one round. It fitted U(2.96, 6.95) and passed held-out, indistinguishable from the reference.
- **Caveat:** with only the reference row, importance gives Logic 0.92–0.99 for every simulator, correct or wrong.

## Level 6: P04, four hidden mechanisms

- **System:** the P03 call center (load about 0.78) plus four mechanisms:
  - **M1:** daily cutoff θ ~ U(3, 7).
  - **M2:** 30% of Standard customers are hidden callbacks with Premium priority.
  - **M3:** Agent 3 is reserved for Premium customers and callbacks in periods 3–5 and 10–12.
  - **M4:** calls that started after a wait of more than 5 minutes last 1.3× longer.
- **Prompt:** incorrect description (fixed 3-minute cutoff), plus "the description may be inaccurate; the data are the ground truth".
- **Arms:** feedback vs no feedback, 3 replicates each.
- **Outcome:**
  - All feedback agents passed in round 1, so the loop never ran.
  - Two no-feedback agents recovered M1–M3 exactly. M4 was mostly missed.
  - All 7 simulators, the reference included, pass held-out.
  - Approximate models pass too: the test has limited power and gives no measure of sharpness.

---

## What this sequence shows

1. With a full event log, agents recover hidden rules without feedback, so the feedback arm cannot win.
2. Feedback helps when the agent starts from a wrong model (P03b and P03c, adapt).
3. Certification needs a dependence-aware null (P03) and a sharpness measure (P04).
4. Importance shares are not reliable on their own. They must be read with the absolute W values.

## Planned next level

Hide the mechanisms from the data: release only per-period aggregates, or drop agent and customer ids from the log. Alternatively, make the mechanisms matter more, so that approximate models fail.
