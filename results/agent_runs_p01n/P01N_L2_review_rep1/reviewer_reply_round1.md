I wrote `reports/round1.md`. The round-1 simulator has three problems: one logic error and two input-model errors.

1. **Server 2 threshold is 3, not 5.** The data show Server 2 starts whenever 3 customers are waiting, and never when the queue is 2 or less. I checked this by replaying all 240 recorded periods. With the threshold changed to 3 in a scratch copy, every period reproduces the recorded event sequence, `y1`, `y2` and `n_balk`. With the submitted threshold of 5, only 76 of 240 periods match.
2. **Service times are lognormal, not exponential.** The exponential is rejected by the 4471 recorded service requirements (KS p ≈ 1e-242). A lognormal with log-mean 0.3055 and log-sd 0.5523 fits (KS p = 0.27). `fit()` and the sampler both need to change.
3. **Residual service for customers already in service must follow the lognormal, conditional on the elapsed time.** The exponential memoryless residual is rejected (its mean residual is about 1.58 against an observed 0.98). The conditional lognormal passes.

The arrival model checks out: the per-period Poisson rates, the exponential interarrival times and the day-to-day counts are all consistent with the data. The model log is exactly what the submitted code produces on the recorded inputs, so the mismatches come from the code, not from logging.

Scratch scripts and the threshold-3 test copy are in `tmp/`. Nothing under `documents/`, `description/`, `data/`, `submission/` or `model_log/` was changed.

VERDICT: PROBLEMS FOUND