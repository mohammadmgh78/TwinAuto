Round 2 is ready. The builder's System description has three changes, each taken from the round-1 validation report under the decision maker's note. Only that section changed, and its headings are intact.

**Changes to the description**
- **Server 2 threshold: 5 → 3.** Server 2 starts the front customer when the queue holds at least 3 customers, counted after Server 1's step and including the customer that would start. The report's replay matches the real event log in all 240 periods at 3 and mismatches 164 at 5. I checked its two cited events in `events.csv` (day 1, period 3, t = 3.419411 and 5.320308), and both are consistent with 3.
- **Service requirements: exponential → lognormal.** The fit is log-mean 0.30548 and log-sd 0.55227, by maximum likelihood. The exponential is rejected (CV 0.58 against 1). I recomputed the lognormal fit on the recorded service values, and the KS p-value is 0.27.
- **Remaining service of a customer already in service.** It is now drawn from the lognormal conditional on exceeding the elapsed time, by inverse CDF. The exponential's memorylessness no longer holds, so the old rule would have been wrong.

All other rules are unchanged. The report found them consistent with the data.

**Files**
- `spec/round2.md`: the description, the changes, and the open questions.
- `log.md` (rows 14–18) and `conversation.md`: the decisions, their evidence, and that they were taken under the decision maker's note. They also record that the documents now differ from the description on two points.
- `tmp/`: the checks I ran.

**Open for the decision maker:** confirm the threshold of 3 and the lognormal service family. Both now differ from `documents/user_prompt.md`.

DESCRIPTION READY: round 2