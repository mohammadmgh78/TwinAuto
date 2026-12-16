I wrote `reports/round1.md`. The verdict is **PROBLEMS FOUND**, with two problems.

1. **Server 2 starts at 3 waiting customers, not 5.** In the real log, Server 2 started with 3 or 4 waiting in 892 of its 1071 starts, and never with 2 or fewer. Round 1 uses 5. Replaying the 240 recorded periods, round 1 reproduces the real event sequence in only 76 of them. Changing only the threshold to 3 in a scratch copy reproduces all 240 exactly, including the y1 and y2 outputs.
2. **Service times are not exponential.** The coefficient of variation is 0.58, and the exponential is rejected (KS p ≈ 1e-242). A lognormal fits well (σ = 0.552, log-mean 0.306, KS p = 0.27), with no difference between servers or periods. The effect on total balks is inconclusive over 15 days, so I report the shape, not a specific balk error.

Everything else I checked is in the report: the capacity of 8, Server 1's rule, the event ordering at ties, window splitting, the arrival-rate fit, and that `model_log/round1.csv` is exactly what the round-1 code produces.

Scratch scripts and variants are in `tmp/`. I changed nothing in the protected folders.

VERDICT: PROBLEMS FOUND