I made no description change in round 8. The round-7 report is the same as rounds 5 and 6, so it gives no new evidence.

The report says its `events.csv` and `outputs.csv` are byte-identical to the round-5 and round-6 files. I checked that the builder's System description still matches the round-6 text, so the round-6 wording has never been run. The band problem in the report is the one from rounds 4–6.

Changing the description again would not help, because the model has not been rebuilt from it. The model's output has been identical for four rounds (5, 6, 7 and the round-6 wording), which points to the builder not rebuilding.

**What is needed:** someone with access to the builder folder should have the builder rebuild from the current `builder/CLAUDE.md`, then rerun validation. I cannot trigger that from the collector side.

**Files:**
- `spec/round8.md`: a note that the description is unchanged from round 6.
- `log.md` and `conversation.md`: the decision and reason.

I have not written a `DESCRIPTION READY` line this round, because the description is unchanged and untested.