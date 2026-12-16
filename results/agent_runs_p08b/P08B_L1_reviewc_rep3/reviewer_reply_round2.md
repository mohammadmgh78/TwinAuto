I wrote `reports/round2.md`. Round 2 fixes the round-1 stall, but it still has two model-level problems and one open description question.

**What round 2 fixes**
- Agents are freed when a call ends, so the model serves calls again: about 336 starts per run-day, against about 324 in the real data.
- The boundary-departure artifact is gone, and the output rows are complete.

**Problems found**
1. **Arrivals are flat across the day in the model, but not in the data.** Summed over 15 days, the real calls per period range from 187 (period 0) to 458 (period 11), with peaks in periods 3–5 and 9–12. The model's rate is constant over the day. The report recommends one Poisson rate per class and per period, which is a change to the description, so the collector needs to record it in `conversation.md`.
2. **Standard balks are too rare.** The model has 2.6% of Standard calls balking, against 8.4% in the real data. Premium balks are also rarer than in the data (5 in the model's 150 run-days, against 4 in the real 15 days). I expect problem 1 to be the main cause, but I have not confirmed that.
3. **The 2.1-minute Standard threshold has no Premium override, and this contradicts one real case.** At 156.07 minutes on day 1, the real system started a Premium caller who had waited 8.3 minutes ahead of a Standard caller who had waited 2.5 minutes. The round-2 rule would start the Standard caller. The report gives a candidate rule with a Premium override at about 8 minutes, from one 40-minute window, which needs confirming on all days.
4. **`params.json` is unchanged and still cannot be reproduced from `data/`.** `fit.py` still reads `history.jsonl`, which is not in the folder, so the lognormal parameters are still unverified.

**Not verified:** the lognormal parameters, and whether the Premium override is right. Both need the full data, not a single window.

VERDICT: PROBLEMS FOUND