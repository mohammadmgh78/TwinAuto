Round 3 is written. The round 2 logic replay is clean, so the change is to the service input model.

**What the report shows**
- **Part 1 (logic):** 9132 steps, 0 mismatches, no errors. The logic from round 2 stays as it is.
- **Part 2 (inputs):** the two configurations where only service is simulated are flagged (y1 and y2, Holm p = 0.021), and both overpredict waits (mean PIT 0.46 and 0.48). Service carries 62–68% of the importance. Arrivals are not flagged.

**What I changed in the System description**
- **Service family:** exponential replaced by lognormal, with μ and σ fitted by maximum likelihood on the logs of the service times. The decision maker named the exponential, but the report's flag, together with the round 1 data (coefficient of variation 0.50, KS p ≈ 0), contradicts it. Under the standing note I followed the evidence. Among the families I tested on the recorded service times, the lognormal has the best AIC (15114, against 15283 for the gamma and 19204 for the exponential). Its KS p is 0.97.
- **Remaining service of customers already in service:** the memoryless draw no longer holds under lognormal, so the description now gives the exact conditional draw: given the requirement exceeds the elapsed time.
- **Unchanged:** Poisson arrivals with a rate per period, one service distribution across the day (log-service means are stable across periods), and all logic.

**Files**
- `builder/CLAUDE.md`: the System description section only.
- `spec/round3.md`, `log.md`, `conversation.md`: updated as in earlier rounds.
- `tmp/service_families.py` and `tmp/service_lognormal.py`: the family comparison.

**For the decision maker:** the lognormal replaces the exponential you named. The data favour it over the gamma but do not prove it is the true family. If you overrule the change, the exponential must be restored and the next report will show whether the flag returns.

DESCRIPTION READY: round 3