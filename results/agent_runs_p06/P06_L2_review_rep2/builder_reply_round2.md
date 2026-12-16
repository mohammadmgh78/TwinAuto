The model is rebuilt for the current System description. The collector changed three things since my last build, and I updated `sim/` for each. Nothing has been validated against history.

**Files read since my previous message:** `CLAUDE.md` (full, re-read from disk). I also ran a Grep over `sim/` to locate the exponential and `mu` references. `fit()` reads `data/history.jsonl` when I regenerate `params.json`. I did not read `data/events.csv`.

**What changed**
1. **Rule 1 (queue discipline).** Old: take the longest-waiting Standard customer W if `w ≥ 5`. New: take W if `w + 0.5 × n_S ≥ 5`, where `n_S` counts all waiting Standard customers, including W. Implemented in `_select_from_queue`.
2. **Service requirements.** Old: exponential with one rate μ. New: lognormal with `ln X ~ Normal(m, s)`, shared across types, agents and periods. `fit()` returns `m` = mean of the logs and `s` = the divisor-n standard deviation of the logs. Fitted values are m ≈ 0.9887 and s ≈ 0.4696 (4,574 requirements). `params.json` now holds `m` and `s` in place of `mu`. Each started service draws `rng.lognormal(m, s)`.
3. **Remaining service at `t_start`.** Old: exponential, memoryless. New: `total = F⁻¹(F(e) + U(1 − F(e)))` with `F` the lognormal CDF and `U ~ Uniform(0,1)`, drawn from `rng`. Remaining service is `total − e`.

**Compared and unchanged.** The arrivals, the same-instant ordering, the outputs, and the interface all match the current text. The key lines I checked were:
- "Premium calls and Standard calls are two independent Poisson processes" and the MLE rate `arrivals / (days × 30)`.
- "Rule 1 is checked only at the instant an agent becomes free."
- "departures… in order of agent number (1, then 2, then 3)… Premium arrivals before Standard arrivals."
- The `fixed`, `state`, `ids` and `record` interface requirements.

**Choices I made where the text left room. Please redirect if any are wrong:**
- The conditional total is clamped to be at least `e`. The quantile probability is clamped to `[1e-12, 1 − 1e-12]` to avoid floating-point edge cases.

**Bug found and fixed.** The state-initialisation loop reused the name `s` for an agent dict, which would have overwritten the lognormal standard deviation. The new tests caught it before this report.

**Tests.** `tmp/test_logic.py` passes. It covers the hand-traced queue rules, including rule 1 at `n_S` = 2, 3 and 4 (thresholds 4, 4.5 and 5). It also checks that the conditional remaining service is never below `e` and always departs after `t_start`. A single default-parameter period runs from `params.json`.

**Not done.** I did not check the lognormal or Poisson fits against the recorded inputs. That check is optional and is left to the validation team.

READY FOR REVIEW. Updated `sim/fit.py`, `sim/simulator.py` and `sim/params.json` to the lognormal service model and the new rule 1. Logic tests in `tmp/` pass.