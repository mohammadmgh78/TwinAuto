Round 2 is ready. The only change is the Standard threshold in the logic, which the round 1 report's evidence supports.

**What changed**

- **Rule 1 of "agent becomes free":** the threshold for taking the longest-waiting Standard customer is now `5 − 0.5 × n_S` minutes, where n_S is the number of Standard customers waiting. This replaces the fixed 5 minutes. The round 1 report had 257 mismatches, all in the choice between Premium and Standard. In the real system, agents take Standard customers at shorter waits when more Standard customers are waiting. The report's table of waits by number waiting is consistent with this formula in every cell. A fixed 5 minutes is not. Two other slopes also fail the table.
- Premium counts do not enter the rule. The report's best predictor uses only Standard quantities.

**What I did not change, and why**

- **Service family (exponential):** Part 2 has one significant result, for service simulated and y2 with a Holm p of 0.007. That run also includes the choice error, which makes Standard waits look too long, so the test cannot separate the two causes. The round 1 log records that the service data also look non-exponential (CV 0.50). I kept exponential, and the next report will decide it.
- **Arrivals:** several Part 2 rows have W above the 95% value, but their Holm p-values are 0.11 to 0.89, so I did not act on them.

**Decisions taken under the decision maker's note**

- The Standard-threshold change overrides their documented rule of 5 minutes. The evidence is the report's own table, recorded in `conversation.md` and `log.md` (decision 10). If the decision maker disagrees, the rule should go back and the table should be reviewed.

**Open for the decision maker**

- The formula gives a threshold of zero or less once n_S reaches 10. The report has few decisions with n_S ≥ 6, so the rule is untested there.
- Service family: exponential is kept, pending the next report.
- Same-instant order (departures first, Premium first among simultaneous arrivals) is still my assumption and was not tested.

**Files**

- `builder/CLAUDE.md`: only the System description section changed, and I checked the diff against the original.
- `spec/round2.md`: the description, changes, and open questions.
- `log.md`: decisions 10–13 with their report evidence.
- `tmp/check_threshold.py`: the threshold check.

DESCRIPTION READY: round 2