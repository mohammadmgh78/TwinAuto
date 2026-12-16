Round 2 is fixed. The Server 2 threshold is now 3, and the simulator reproduces the real event log in all 240 recorded periods. I wrote `reports/round2.md` with the verdict **NO PROBLEM FOUND**.

- **Fixed:** the only change from round 1 is the threshold (5 → 3). Replaying the recorded inputs, the round-2 code matches the real event log exactly in 240 of 240 periods, and `model_log/round2.csv` does too.
- **Also checked:** the state hand-off at a split time (120 periods, all match), the input-model fit (arrival rates, lognormal parameters and tails), and that service times do not depend on server or congestion.
- **Open residual, not reported as a problem:** the real data have 114 balks against about 91 (sd 10) in stochastic runs. The probability is about 0.02, and the excess is mostly in periods 4 and 5. Resampling service values does not explain it, and I found no rule that does. It could be chance. The report asks the collector to check balks by day, and the next round's validation to compare balk counts from stochastic runs.

Scratch scripts are in `tmp/`. I did not change anything in `documents/`, `description/`, `data/`, `submission/` or `model_log/`.

VERDICT: NO PROBLEM FOUND