Round 2 is written, and the builder's System description now carries the changes from the round 1 report.

**What changed, and why**
1. **Agent 3 waits on the phones before going back.** After a call ends with nobody waiting, Agent 3 stays idle on the phones for 10 minutes. It takes an arriving caller at once when Agents 1 and 2 are busy, and returns to the back office if no caller comes. The report puts the window between 9.7 and 11.0 minutes, and I chose 10. I checked the lower bound in the data: the 133 arrivals that Agent 3 took at once all came within 9.72 minutes of its last idle completion.
2. **Separate service distributions.** Agents 1 and 2 share one lognormal, and Agent 3 has its own lognormal, which is also a lognormal but with different parameters. This follows the report's problems 2 and 3. I checked the fits: Agent 3's log-mean is 1.69 against about 0.99 for Agents 1 and 2, with the same spread.
3. **Agent 3's idle state at a period start is stated explicitly.** The simulator's input state does not show it, so the description now says how to infer it.

**Where I departed from the documents**
Both changes contradict `documents/user_prompt.md` ("goes back to the back office at once" and "same distribution for all agents"). Following `decision_maker_note.md`, I went with the evidence and recorded the decision in `conversation.md` and `log.md`. The decision maker should be told about both when available.

**Not verified**
- The report's check against `data/outputs.csv` could not be repeated, because that file is not in `data/`. The recorded outputs are in `history.jsonl`.
- I did not confirm the report's 11.0-minute upper bound.

**Open questions** (in `spec/round2.md`)
- Whether the idle window should be exactly 10 minutes or fitted from the data.
- Whether an arrival at the exact moment of the timeout is taken by Agent 3 (as written, yes).
- The round 1 open questions are still open: same-instant order, whether the arriving caller counts toward the 4-caller threshold, the start-of-day state, and whether arrival rates vary by day.

The builder's file reported a change on disk while I was editing it. I did not touch anything beyond the System description section, and that section matches what I wrote.

Files: `spec/round2.md`, `log.md`, `conversation.md`, and the analysis script `tmp/r2_check.py`.

DESCRIPTION READY: round 2