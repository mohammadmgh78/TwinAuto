I wrote `reports/round2.md`. Round 2 has one problem, and its verdict is `PROBLEMS FOUND`.

**Problem: the Standard-versus-Premium choice is deterministic, and its threshold depends on the number of waiting Standard customers.** Round 2 draws S\* with probability q(w), a step function of the Standard's wait alone. The real system takes S\* when **w + 0.5 × nS ≥ 5**, where nS counts all waiting Standard customers, including S\*, and otherwise takes P\*. This rule gets all 1,091 real decisions with both types waiting right. The round-2 q(w) matches the Standard share in aggregate but misses the nS effect. Its residuals run from −0.35 with one Standard waiting to +0.31 with four or more. When I replay the 240 recorded periods, round 2 reproduces the real start sequence in 151 periods for every seed, while a scratch variant with the deterministic rule reproduces all 240 for every seed.

**Checked and correct:**
- The no-Standard and no-Premium cases: 273 of 273 and 872 of 872 real decisions.
- Premium is first-come, and a Standard waiting 5 minutes or more is always taken.
- The lognormal service fit: its parameters match my recalculation, and KS p = 0.97.
- The inverse-CDF remaining-service draw.
- The service durations in the model log match the recorded list.

**Caveats:**
- The threshold constants (5 and 0.5) come from a grid search on these same 1,091 decisions. They fit exactly, but the collector should confirm them on any further records.
- The remaining-service path is not exercised by the recorded states, so I checked it only by direct test of the draw.

VERDICT: PROBLEMS FOUND