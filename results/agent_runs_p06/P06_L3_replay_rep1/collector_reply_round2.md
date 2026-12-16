Round 2 is written. The round 1 report failed the logic check, so I changed two rules in the description. I did not end with `NO CHANGE`.

**What the report showed**
- **C2 type choice (257 of 1091 mismatches):** the real system took a Standard customer at a wait below 5 minutes whenever many Standard customers were waiting. In every cell the real threshold is 5 − 0.5k minutes, where k is the number of Standard customers waiting: 4.5 for k = 1, 4.0 for k = 2, 3.5 for k = 3, 3.0 for k = 4, 2.5 for k = 5. Below the threshold the real system never took a Standard customer.
- **C3 order within Premium (385 mismatches):** the real system took the Premium customer who had waited longest in all 1838 starts. The documents say most recently called. The model with the documents' rule matched in only 1453 of 1838.
- **C4, C5, timing and bookkeeping:** no mismatches.
- **Part 2:** mixed. It has two configurations with Holm p < 0.05, but since Part 1 shows logic errors, I did not use them to change input models.

**Changes in the description**
1. Rule 1: a Standard customer is taken if its wait is at least 5 − 0.5 × k minutes.
2. Rule 2: the Premium customer who arrived earliest is taken (first come, first served), replacing the most recent.

Rules 3, arrivals, service, event order and the input models are unchanged.

**Evidence checks:** I looked up the cited events in `events.csv`. For example, on day 1 period 3, at 5.903 min, Premium customer 5 (arrived 4.706) was taken over the later Premium customer 6. On day 1 period 4, at 20.724 min, a Standard customer with a 4.74-min wait was taken with 3 Standard waiting.

**Decision under the decision maker's note:** the Premium change contradicts their written wording, so I followed the report and recorded it in `conversation.md`. The decision maker should confirm both rules when available. The threshold formula is read from 0.5-minute bucket edges, so its exact intercept and slope could differ slightly. Round 2's report should confirm them.

**Still open:** service is still exponential. The documents name it, and round 1 does not clearly contradict it, but my earlier data analysis (CV 0.50, KS p < 0.001) still stands. If round 2 shows service problems, that will settle it.

**Files:**
- `builder/CLAUDE.md`: only the `## System description` section changed. I checked the bytes outside it are identical and that the section has no stray headings.
- `collector/spec/round2.md`: the description, changes and open questions.
- `collector/log.md` and `collector/conversation.md`: round 2 entries added.

DESCRIPTION READY: round 2