Round 2 is written. The round 1 report found two problems, and I changed the description for both. The decision maker is still unavailable, so under the standing note I followed the evidence and recorded both changes in `conversation.md`.

**Changes**

1. **Standard override rule.** The 5-minute test on the Standard customer's wait alone is replaced by `(t − arr(S*)) + N_S / 2 ≥ 5`, where N_S is the number of Standard customers waiting. The report says this rule reproduces all 240 periods exactly. It also says the documented 5-minute rule is wrong in 257 of the 1,091 real decisions where both types were waiting. I checked the cited event (day 1, period 4, t = 6.884954, agent 1) in `events.csv`, and it matches. The report does not explain the factor 1/2, so this is an empirical rule.

2. **Service distribution.** Exponential is replaced by lognormal, fitted as the mean and standard deviation of the logs of the recorded service values. The report's KS test gives D = 0.007 and p = 0.97 for the lognormal, against p ≈ 0 for the exponential. A customer already in service with no recorded requirement now gets its remaining time from the lognormal conditioned on exceeding its elapsed time, because the exponential's memorylessness no longer applies.

The arrival model and the same-instant order are unchanged from round 1.

**Caveats**
- I did not rerun the report's statistical checks. The lognormal fit is in-sample only: the report used the same 15 days for fitting and checking.
- The evidence for the lognormal is the report's KS and predictive checks. My own round 1 analysis showed the data are not exponential, but I did not independently confirm the lognormal.

**Files**
- The System description in the builder's `CLAUDE.md` is replaced. A check confirmed that everything outside that section is unchanged.
- `spec/round2.md` holds the description, the changes, and the open questions.
- `log.md` has entries L12–L15 with the report lines and the event check behind each change.

**Open questions for the decision maker**
- Whether the real call centre really uses the 1/2 factor on the Standard queue length, which departs from the documented 5-minute rule.
- Round 1's open questions are still unanswered: the order of events at the same instant, and whether the Poisson arrival model is right.

DESCRIPTION READY: round 2