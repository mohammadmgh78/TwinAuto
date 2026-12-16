Round 2 is written. The validation report had one logic problem, and I changed the rule it points to.

**What the report showed**
- **Part 1, C2 (which type is taken when both wait):** 257 of 1091 decisions mismatched. The other components (C1, C3, C4, C5, timing, bookkeeping) had zero mismatches.
- The real system took the longest-waiting Standard customer at a shorter wait than the 5 minutes in the documents. The cell boundaries fit a threshold of 5 − 0.5 × n_S minutes exactly, where n_S is the number of waiting Standard customers: 4.5 for 1, 4.0 for 2, 3.5 for 3, 3.0 for 4, 2.5 for 5.
- I checked two cited examples in `events.csv` (day 1, period 4, at 6.885 and 20.724). Both match the report's queue states and the new rule.

**What I changed**
- The Standard step of the selection rule now uses 5 − 0.5 × n_S minutes, with "at least" kept. This overrules the 5-minute threshold in `documents/user_prompt.md`. The decision maker was unavailable, so I recorded the decision in `conversation.md` under their note. If they overrule it, the rule goes back to 5 minutes.
- Nothing else in the logic changed.
- I did not change the arrival or service families. Part 2 has one rejected test, p = 0.014 for y2 in the configuration with simulated service. That configuration also includes the logic error, so I can't read the input models from it yet. I'll re-read it after the next report.

**Open items (recorded in `spec/round2.md` and `log.md`)**
- The formula is well supported for 1 to 5 waiting Standard customers. Beyond that it's extrapolated; at 10 or more it gives a threshold of zero or less, so a Standard customer is always taken.
- The report's best predictor pair did not include the Premium queue. The cells I checked fit without it, but I haven't tested that.

**Files**
- `builder/CLAUDE.md`: only the `## System description` section changed, and I checked this against a pre-edit copy. The line endings are unchanged.
- `spec/round2.md`: the new description, the changes, and the open questions.
- `log.md` and `conversation.md`: round-2 decisions with their evidence.

DESCRIPTION READY: round 2