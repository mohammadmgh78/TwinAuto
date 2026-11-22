# E0 results: harness check on P01 (2026-11-07)

The reference simulator is used as the candidate, so its logic is correct by construction.

**Reproduce (from the TwinAuto folder):**

```bash
python -I problems/P01_helpdesk/reference/make_history.py
python -I engine/e0.py --parts ABD
python -I engine/e0.py --parts C --M 200 --workers 10
```

Raw outputs are in `e0_partA.json` … `e0_partD.json` and `partC.log`.

## Setup changes made during E0

- **Arrival rates and capacity retuned.** The first rates (0.6–1.1 per min, K = 10) kept Server 2 busy in 98% of periods, so the overflow rule barely mattered. The new profile has two daily peaks with K = 8: Server 2 works in about 70–75% of periods, and 13–18% of periods see balking. `problem.md` is updated.
- **Bug fixed in the reference simulator.** When generating history, jobs carried into a period had their remaining service time re-drawn instead of using their recorded requirement. Part A caught this, because replay matched in only 24% of periods before the fix.

## Results

| Part | Check | Result | Verdict |
|---|---|---|---|
| A | Full-trace replay reproduces history (certification data, 240 periods) | Max difference 0 for both outputs. Event logs identical in 100% of periods. Exceedance test accepts | ✅ |
| B | One history, true input models (R = 99, T = 240) | No configuration rejects for either output (smallest Holm p = 0.85) | ✅ |
| B | One history, input models fitted on repair data | Marginal test rejects for Y1 (Holm p = 0.020). Everything else passes | ⚠️ see below |
| C | Type I error over 200 histories, true input models (R = 19) | Holm family rejection: Y1 3.0%, Y2 4.5%. Per configuration 1.5–5.5%. MC standard error about 1.5% | ✅ calibrated |
| C | Type I error, fitted input models | Holm family rejection: **Y1 11.5%, Y2 12%**. Y1 per configuration: 15.5% (all simulated), 5.5% (service fixed), 16% (service simulated) | ⚠️ inflated |
| D | W₁ noise floor under the null | Mean null W₁ = 0.065, 0.035, 0.020, 0.014 at T = 24, 80, 240, 480. The 0.31/√T estimate is within 2% at every T | ✅ |

## Main finding: estimated input models inflate false alarms

With correct logic and honestly fitted input models, the subtrace tests reject about 12% of the time at nominal 5%. The pattern suggests:
- **For Y1:** service-model estimation error dominates. Rejection drops to 5.5% when service is fixed to history.
- **For Y2:** arrival-rate estimation error matters. Rejection stays near 10.5% in every configuration that simulates either input.

Each rate is fitted from only 15 days. With T = 240 periods, the test is powerful enough to detect such small fitting errors.

**Why this matters for TwinAuto:**
- **Wasted repair:** in a repair loop, roughly 1 in 8 runs with correct code would be flagged, and an agent could start "fixing" logic that isn't broken.
- **Next step:** the draft already lists this as an open issue (Section 5.3, "Estimated input models"), and E0 now measures it.
- **Remedy tested below:** propagate input-parameter uncertainty with a bootstrap, and calibrate the null for it. This brings false alarms down to about 7%.

## Fix: accounting for input-parameter uncertainty (2026-11-07)

Code: [engine/uncertainty.py](../../engine/uncertainty.py). Use `calibrate=True` in `subtrace_tests`.

1. **Day-bootstrap ensemble:** resample the 15 repair days with replacement and refit the input models, 20 times. Replications cycle through the 20 fitted parameter sets.
2. **Calibrated null:** every period shares the same fitted parameters, so a common estimation error shifts all PIT values together. That breaks the i.i.d. null. Each null draw instead:
   - picks one parameter set as a stand-in truth,
   - takes one of its replications per period as a pseudo-observation,
   - computes its PIT against the other parameter sets' replications only.

   This needs no extra simulation.

**Type I error with correct logic** (T = 240, Holm family across 3 configurations):

| Variant | Histories | R | Y1 | Y2 |
|---|---|---|---|---|
| True input models | 150 | 40 | 2.7% | 4.0% |
| Fitted models, i.i.d. null | 150 | 40 | 13.3% | 14.0% |
| Bootstrap mixture, i.i.d. null | 150 | 40 | 14.0% | 12.0% |
| Bootstrap + calibrated null, first version (10 sets; own set included in comparison) | 150 | 40 | 10.7% | 12.7% |
| **Bootstrap + calibrated null, fixed (20 sets; own set excluded)** | 100 | 40 | **7.0%** | **7.0%** |

The Monte Carlo standard error is about 2% at 5%, so 7% is within about one standard error of nominal. Before Holm, the two configurations that simulate service still reject Y1 10–12% of the time, so the fix is **not fully calibrated per configuration**. Possible next steps: more parameter sets, more replications, or an analytic posterior for the input models. Raw outputs: `e0_partC_v1_4variants.json` (first four rows) and `e0_partC.json` (last row).

**Power check** ([engine/power_check.py](../../engine/power_check.py), main history, R = 100, Holm p-values; minimum attainable p is 0.003 calibrated and 0.001 plain):

| Fault | Logic test (share of periods off by more than ε: Y1, Y2) | Plain fitted test | Calibrated test |
|---|---|---|---|
| None | 0, 0: accept | Rejects all-simulated Y1 (p = 0.029) | Rejects all-simulated Y1 (p = 0.036). This history is one of the ~7% false alarms |
| Overflow rule ignored | 0.70, 0.95: reject | All 6 tests reject | All 6 tests reject |
| Overflow threshold 2 instead of 3 | 0.36, 0.55: reject | All 6 reject | All 6 reject |
| Capacity 10 instead of 8 | 0.05, 0.09: reject Y2 only | None reject | None reject |
| Service mean +10% | 0, 0: accept | Rejects only where service is simulated (all-sim Y1; service-sim Y1 and Y2) | Same |

**What this shows:**
- **No lost power on these faults:** the calibration costs no detection on the faults that matter here.
- **Input-fault signature holds:** the service fault shows the predicted pattern, failing only where service is simulated, while the logic test passes.
- **Rare-event logic faults are hard to see:** the capacity fault is invisible to every subtrace test, and only the logic test flags it, for Y2. Faults that fire only in rare congested periods need the logic test and event-log checks. This is an early E1 finding.

## Attribution: W table and regression tree (extended paper, Sections 3.2–3.3)

Code: [engine/attribution.py](../../engine/attribution.py), [engine/e0_attribution.py](../../engine/e0_attribution.py). Raw output: `attribution.json`.

**Setup:** main history, certification days (T = 240), input models fitted on the repair days, R = 100, B = 100 bootstrap draws. All 4 configurations (arrivals, service; 1 = historical), plus the anchor row (everything historical, real logic) with W = 0. Under a correct model, W₁ has mean 0.020 and 95th percentile 0.037.

**W₁ by configuration (Y1 / Y2):**

| Simulator | 00 all simulated | 01 service historical | 10 arrivals historical | 11 full replay |
|---|---|---|---|---|
| Correct | 0.050 / 0.045 | 0.029 / 0.034 | 0.028 / 0.015 | 0.013 / 0.024 |
| Overflow rule ignored | 0.328 / 0.319 | 0.412 / 0.347 | 0.328 / 0.434 | 0.491 / 0.491 |
| Threshold 2 instead of 3 | 0.221 / 0.116 | 0.291 / 0.141 | 0.214 / 0.228 | 0.411 / 0.409 |
| Capacity 10 instead of 8 | 0.042 / 0.028 | 0.020 / 0.021 | 0.018 / 0.023 | 0.065 / 0.099 |
| Service mean +10% | 0.098 / 0.045 | 0.021 / 0.026 | 0.134 / 0.125 | 0.018 / 0.020 |

**Regression-tree importance (Arrivals / Service / Logic):**

| Simulator | Y1 | Y2 | Expected |
|---|---|---|---|
| Correct | 0.16 / 0.19 / **0.64** | **0.70** / 0.04 / 0.26 | Nothing |
| Overflow rule ignored | 0.02 / 0.11 / **0.87** | 0.12 / 0.01 / **0.87** | Logic ✅ |
| Threshold 2 instead of 3 | 0.09 / 0.20 / **0.71** | 0.40 / 0.16 / **0.45** | Logic ✅ (Y2 less clear) |
| Capacity 10 instead of 8 | 0.09 / **0.56** / 0.35 | **0.48** / 0.18 / 0.34 | Logic ❌ |
| Service mean +10% | 0.05 / **0.93** / 0.02 | 0.40 / **0.55** / 0.05 | Service ✅ (Y2 less clear) |

**Observations:**

1. **Large faults are attributed correctly.** Logic for the overflow-rule faults, and service for the service fault on Y1.
2. **The correct simulator gets "Logic = 0.64".** The anchor row is set to W = 0, but even a perfect model has W₁ around 0.020 at T = 240, because of finite data. The tree reads that noise floor as a logic effect. Importance scores are shares that always sum to 1, so they can't say "nothing is wrong". Absolute W values compared with the null (95th percentile 0.037) are needed alongside.
3. **Small, rare-event logic faults are misattributed.** For capacity 10 instead of 8, only full replay stands out (W = 0.065 / 0.099, above 0.037). Yet the tree gives the most importance to service (Y1) and arrivals (Y2). With two inputs and one logic factor that differs only in the anchor row, the design has few rows to separate effects.
4. **Estimation error shows up as input importance.** For the correct simulator, Y2's importance goes to arrivals, because the all-simulated configuration has W = 0.045, above the null 95th percentile. That's the fitted-parameter effect found in Part C.
5. **The linear model is not identifiable here.** The logic factor equals 1 only in the anchor row, so Logic, Arrivals×Logic and Service×Logic are aliased. Only the tree results are reported.
6. **Full replay with a logic fault drives W towards its maximum of 0.5.** Replay is deterministic, so any mismatch puts the PIT at exactly 0 or 1.

**Possible changes to test:**
- Set the anchor row to null W draws, i.e. what a correct model would give, rather than 0.
- Report importance together with each effect's absolute size against the null.
- Run attribution only when at least one configuration exceeds the null threshold.

## Not done yet in E0

- **Joint test:** the Rosenblatt test of (Y1, Y2), ported from your bivariate notebook. Outputs are currently tested separately.
- **Tandem check:** a check that the engine reproduces your tandem-queue results.
- **Practical significance:** the practical-significance test from Section 2.4.
- **Logic invariants:** event-log checks for capacity, R1, FIFO and conservation, which E1 needs.
