Round 2 is written. Both problems in the round 1 report are fixed in the builder's System description, and nothing else in that file changed.

**Changes made**
- **Standard-wait threshold (report problem 1):** the fixed 5-minute rule is replaced by `5 − 0.5 × nS`, where nS is the number of Standard customers waiting, including the earliest one. The report's replay of all 240 periods matches every event and output with this rule. The round 1 rule mismatched 65 periods. I checked the cited event in `events.csv` (day 1, period 4, t = 6.884954) and it matches.
- **Service family (report problem 2):** exponential is replaced by lognormal, fitted by maximum likelihood on the logs of the recorded service times. I reproduced the report's test: the lognormal fits with KS p = 0.97, and the exponential is rejected (p ≈ 0). This overrides the exponential named in the documents, which the decision maker's note allows when a report clearly contradicts it.
- **Remaining service of customers in progress:** the exponential's memoryless draw no longer holds, so the description now specifies a lognormal draw conditioned on exceeding the elapsed time. The validation report did not test this part.

**Open for the decision maker, when available**
1. The threshold formula is applied for nS = 6 to 9 as well. The data only weakly support it there, since the 25 choices with nS ≥ 6 all fit the formula but none tests it directly.
2. The lognormal change to the service family, which overrides the documents.
3. The conditional draw for customers in progress, which has no data check yet.
4. The order of processing at the same instant, carried over from round 1.

Both changes and their evidence are recorded in `spec/round2.md`, `log.md` (R2-1 to R2-5), and `conversation.md`.

DESCRIPTION READY: round 2