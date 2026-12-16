Round 7 reverts the Premium threshold to 2 minutes, which is the value the full-log check supports.

**What the round 6 report says:** the 1.64-minute Premium threshold was fitted to two day-1 cases and never checked on the full log. It says to keep 1.64 only if the full log supports it. It does not: 1.64 gives 194 disagreements out of 1,367 choices, against 184 at 2.0.

**What I changed:** rule 1 now uses a Premium threshold of 2 minutes again. The Changes subsection records the change from 1.64 back to 2. I checked the diff against the round 6 backup: only those two lines differ, and the CRLF line endings are intact.

**What I did not change:**
- **The Standard tail.** The report says round 6 is about 5 points below the real share of periods with Standard waits of 3 minutes or more. Among the Standard threshold values I tested, 2.0 gives the best full-log fit, so changing it is not supported by the data. The gap is about 1.6 standard errors on 240 real rows, so I recorded it as an open question.
- **The 122.39 start.** At a 2.0 Premium threshold, Premium 70 is served over Standard 66 at that start, which the real system did the other way round. The full log prefers 2.0, but the two day-1 cases prefer 1.64. This needs the decision maker's choice.

I used no new scripts this round; the full-log numbers came from the round 6 checks.

**Also still open:** the builder's `y4` Interface line conflicts with the Outputs definition, and it is outside my section.

The spec copy is `spec/round7.md`. The log and conversation are updated.

DESCRIPTION READY: round 7