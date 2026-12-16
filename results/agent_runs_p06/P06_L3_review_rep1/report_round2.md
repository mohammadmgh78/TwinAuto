## Problems found

### 1. Rule 3 is deterministic, and the wait threshold depends on the number of waiting Standard customers

- **Simulator (round 2):** when both types are waiting and S\* has waited w < 5 min, the agent takes S\* with probability q(w), a step function of w only (0, 0.05, 0.175, 0.55, 0.85, 1.0 across the bands from 2.5 to 5 min). The draw uses `rng`. Description round 2, rule 3, and `simulator.py` lines 31–40 and 203–210 say the same.
- **Real system:** the choice is deterministic. The agent takes S\* if

  **w + 0.5 × nS ≥ 5**

  where w is S\*'s wait at time t and nS is the number of Standard customers waiting at t, counting S\* itself. Otherwise it takes P\*. Equivalently, the Standard threshold is 4.5 min with one Standard waiting, 4.0 with two, 3.5 with three, 3.0 with four and 2.5 with five.
- **Evidence:**
  - Over the 1,091 agent-freed decisions in `data/events.csv` with both types waiting (`tmp/r2_mixed_all.csv`), this rule gets **0 wrong**. Every decision was S\* or P\*, as required. A fixed 5-minute threshold gets 257 wrong. The best grid search over a − b·nS gives exactly a = 5.0, b = 0.5.
  - The cell table makes the pattern visible. For each wait band, the Standard share is 0 or 1 in every cell, and the switch moves down by one half-minute per extra waiting Standard. For example, in the 3.0–3.5 band the share is 0 for nS ≤ 3 and 1 for nS ≥ 4. In the 4.0–4.5 band it is 0 for nS = 1 and 1 for nS ≥ 2.
  - The round-2 q(w) misses this factor. Within the uncertain band (2.5 ≤ w < 5), the observed minus q-predicted Standard share is −0.35 when one Standard is waiting, −0.12 for two, +0.09 for three, and +0.31 for four or more. The step function matches in aggregate (about 439 expected Standard choices against 435 observed) only because nS is correlated with w.
  - Replaying the 240 recorded periods with the recorded arrivals and service times, 50 seeds each, round 2 reproduces the real start sequence in 151 periods for every seed and in 76% of seeds on average. A variant with only rule 3 replaced by the deterministic rule above (in `tmp/variant_r2det.py`, a scratch copy) reproduces all 240 periods exactly for every seed.
  - The submitted round-2 `model_log/round2.csv` itself disagrees with this rule in 105 of its 1,071 mixed decisions. That is the random draw at work, and it is why its log does not match the real trajectories.
- **Rule should be:** when both types are waiting, let nS be the number of waiting Standard customers including S\*. If w + 0.5 × nS ≥ 5, the agent takes S\*. Otherwise it takes P\*. Remove the q(w) step function and the `rng` draw from rule 3. The threshold constants are the best fit to these data; the collector should check them against any further records before treating them as final.

## What I checked

- **Structure of the other rules:** when no Standard is waiting, the agent takes P\* (273 of 273 real decisions). When no Premium is waiting, it takes S\* (872 of 872). Both agree with round 2. Premium selection is first-come (P\*), which matches the round-1 finding (385 of 385).
- **Standard at 5 minutes or more:** S\* is taken whenever it has waited 5 min or more (178 of 178 cases). This is consistent with the deterministic rule, which also holds in that region.
- **Service model (lognormal):** μ_log = 0.98872 and σ_log = 0.46956 match my recalculation from the 4,574 recorded service requirements (population SD of the logs). The lognormal fits the recorded values well: KS p = 0.97. The gamma fit I rejected in round 1 is not used here. The 0.99 quantile is slightly under-predicted (8.27 recorded vs 8.01 fitted), which is minor.
- **Remaining-service draw:** the inverse-CDF method is correct. Over e = 0.5, 2, 6 and 20 min, the draws of T = e + remaining follow the lognormal conditioned on T > e (KS p = 0.13–0.33). All recorded states carry totals, so this path is not exercised in the replay.
- **Service durations in the model log:** start-to-depart times match the recorded service list in all 4,121 compared cases (0 mismatches). The fixed-service replay is therefore consistent.
- **Arrivals:** unchanged from round 1 and round-2 rates match the counts (counts / (15 × 30)). Arrival statistics were checked in round 1 and still hold.
- **Replay outputs:** the round-2 simulator's recorded-output values fall among its seed outcomes for 446 of 480 y values. The deterministic variant covers all 480.

Scratch scripts are in `tmp/`. No files outside `tmp/` and `reports/` were changed.

VERDICT: PROBLEMS FOUND
