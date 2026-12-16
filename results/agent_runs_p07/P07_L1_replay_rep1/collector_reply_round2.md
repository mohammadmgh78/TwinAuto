Round 2 is ready. The validation report had 143 logic mismatches, all in the Premium-or-Standard choice when both are waiting. The data shows the fixed 5-minute threshold is wrong, so I changed it under your standing note.

**What the report showed**
- Steps replayed: 9390. Mismatches: 143, all in C2, the type choice. C1, C3, C4, C5, timing and bookkeeping had none.
- All 143 mismatches occur when the most recent start was a Premium customer. The model almost never takes a Standard customer with a wait below 5 minutes, but the real system often does.

**What the data shows**
- I replayed `events.csv` and extracted all 1335 choices where both types were waiting. The count matches the report.
- The real boundary depends on how many Premium customers have started service since the last Standard start (m). For m = 0 the boundary is 5.0 minutes. For m = 1, 2 and 3 it is about 4.2, 3.4 and 2.6 minutes, which fits a threshold of 5 − 0.8m.
- With a floor of 1 minute, the rule reproduces all 1335 choices. Without the floor it misses one. The floor matters only at m ≥ 5, and only nine decisions in the data have m ≥ 5. So the floor is my least certain choice.

**What I changed**
- Rule 1 now reads: take the longest-waiting Standard customer if its wait is at least T = max(1, 5 − 0.8m) minutes, where m counts Premium starts since the most recent Standard start of the day (or since the day's start if none yet).
- Rules 2 and 3, the arrival rule, service, the same-instant order and the input models are unchanged.
- Part 2 of the report is not evidence about the input models while Part 1 has logic mismatches, so I changed no distribution family.

**Decisions and open questions**
- I recorded the threshold change in `conversation.md` as taken under your note, with the evidence. If you overrule it, the 5-minute rule goes back in.
- Open for you: is the 1-minute floor right? Is "Premium starts since the last Standard start" the real count, or does another count fit the same data? Are the same-instant defaults correct? The report shows no mismatches in C1, C5 or timing, so there is no evidence against them.

**Files**
- `spec/round2.md`: the description, changes and open questions
- `log.md`: the diagnosis, with each analysis script in `tmp/`
- `conversation.md`: the decision and the open questions
- The builder's `CLAUDE.md`: only the System description section changed, and I checked that the rest of the file is byte-identical

DESCRIPTION READY: round 2