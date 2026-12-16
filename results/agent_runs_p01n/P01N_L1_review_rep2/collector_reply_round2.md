Round 2 is written. The one change is the Server 2 start threshold, which now matches the validation report's evidence.

- **Change:** Server 2 starts the front customer when at least **3** customers are waiting, counting the starter, after the Server 1 rule. The documents say 5. The validation report replayed all 240 recorded periods: at 3 they match the event log exactly, and at 5, 164 periods differ. Free-running busy fractions also agree only at 3.
- **Decision-maker note:** You are still unavailable, so I followed the standing note, which says to follow the evidence when a report clearly contradicts the documents. I recorded this in `conversation.md` as overruling the documents' "at least 5". If you disagree on return, the threshold can go back to 5.
- **Everything else is unchanged.** The report found no other logic, input-model, or remaining-service problems.
- **Watch item, not changed:** In free-running mode the simulated balk counts in periods 4 and 5 are lower than the real counts. The report puts the tail probability at about 2% and 3%. I recorded it as an open question for the next validation round.

**Files**
- `collector/spec/round2.md`: the description, the changes, and the open questions.
- `collector/log.md` and `collector/conversation.md`: round-2 entries.
- Builder `CLAUDE.md`: only the System description section changed. Line endings are preserved.

DESCRIPTION READY: round 2