Round 2 is written. The only change is to Server 2's start threshold, which the logic replay in the round 1 report contradicts.

**What changed**
- **Server 2 starts with at least 3 waiting, not 5.** The round 1 report shows the real system starting Server 2 with 3 waiting (739 of 739 cases) and 4 waiting (153 of 153), and never with 0 to 2 waiting. The model only started at 5 or 6. I checked the cited events in `events.csv` (day 1, period 3, t = 3.419 and 5.320); both show the threshold counted after the joining customer is added.
- The description's rule and its "fewer than" clause both now say 3. I checked the builder's `CLAUDE.md`: only that rule line changed, and the rest of the file is identical.

**What I did not change**
- **Input models.** Part 2 of the report was measured with the threshold error still in place. The report itself says logic mismatches make those results say little about the input models, and the rule is to fix logic first. The W values (0.14–0.26, against about 0.05 for a correct model) will be judged on the round 2 report. If they stay high with zero logic mismatches, the exponential service family and the constant service rate are the first suspects.
- **Logic checks with no mismatches:** admission, queue discipline, Server 1, timing and state bookkeeping are unchanged.

**Decision under the standing note.** The documents say "at least 5", and I changed that to 3 because the evidence clearly contradicts it. This is recorded in `conversation.md` for the decision maker to confirm or overrule.

Files are in the collector folder: `spec/round2.md`, `log.md`, `conversation.md`.

DESCRIPTION READY: round 2