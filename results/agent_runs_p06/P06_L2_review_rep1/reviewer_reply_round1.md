Round 1 has problems, and the report is at `reports/round1.md`. Two problems are confirmed by the data; one of them is verified by replay.

**1. The Standard-wait threshold is wrong (verified).** The simulator always uses 5 minutes. In the real system the threshold is `5 − 0.5 × nS`, where nS is the number of Standard customers waiting. Across 1,091 choices where both types were queued, the cut-offs separate cleanly for nS = 1 to 5. Replaying all 240 recorded periods with only this threshold changed reproduces every event and every `y1`/`y2`. The round-1 code mismatches in 65 periods.

**2. Service times are not exponential (strong evidence, not replay-tested).** The coefficient of variation is 0.50 rather than 1. The exponential fit is rejected, and a lognormal (log-mean 0.988, log-sd 0.470) fits well. The distribution does not differ by type, agent or period. The fitted `mu` is correct for the exponential model, but that model is wrong. The description's rule for remaining service of customers in progress also depends on memorylessness, so it would need a conditional draw under a lognormal.

**Checked and correct:** the arrival, departure and tie-break logic; queue order; customer ids; the window handling (splits at three cut points reproduce the single run); the fitting formulas; the round-1 log matches the submitted code; arrivals look Poisson per period.

**Open point:** for nS ≥ 6 the data only show Standard choices with waits of at least 3 minutes, so the formula's extension there is not confirmed.

VERDICT: PROBLEMS FOUND