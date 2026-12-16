Round 3 is ready, and the builder's description is updated.

**Round 2 report, problem 1 (job-type mix): accepted and changed.** The report is right. In `history.jsonl`, the 1,254 arrivals split A 485 (38.7%), B 501 (40.0%), C 268 (21.4%). The documents say one third each, and C is about 9 standard errors low. Under the decision maker's note, I followed the data. Job types are now drawn with probabilities fitted as the shares of arrivals of each type. This overrides the decision maker's written rule, and I recorded it in `conversation.md` as taken under the note. If the decision maker says the one-third rule is right for another reason, it should be reversed.

**Round 2 report, problem 2 (`fit.py` reads `history.jsonl`): carried over and clarified.** The reviewer's copy of `data/` has no `history.jsonl`. Our `data/` has it. The description now names the file and field for every fitting input. I did not adopt the reviewer's depart-minus-start rule, because it leaves out the 19 repairs still in progress at day end.

**Checks**
- The builder's `CLAUDE.md` diff covers only the System description section. Line endings are preserved.
- The round 3 "Changes" section lists only the changes from round 2, which the builder already has.

**Open for you**
- **Builder's data folder:** I cannot see the builder's folder, so please check that its `data/` contains `history.jsonl`. If it does not, the fit cannot run as specified.
- **Type probabilities by period or day:** I kept them constant. The report does not raise this, so I did not analyse it.

**Files**
- `spec/round3.md`
- `log.md` and `conversation.md`: round 3 entries.

DESCRIPTION READY: round 3