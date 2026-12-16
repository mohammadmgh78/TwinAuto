Round 2 is written. The round 1 report showed one logic error, and I fixed it. Part 2 is not used to change any input model yet.

**What the report showed**
- C1 (start or wait) had 133 mismatches. In each, Agent 3 was the only free agent, nobody was waiting before the arrival, and the real system started the arriving caller with Agent 3 while the model made them wait.
- C2, C3, timing and bookkeeping had no mismatches.
- Part 2 has high W values for every configuration. Its own note says it mixes logic and input errors while C1 has mismatches, so I did not change any input model.

**What the data shows**
- Agent 3 takes a caller on arrival, with nobody waiting, only within 10 minutes of his last completion. Of 467 such arrivals, the 133 real starts all came at 9.72 minutes or less after his last completion. The 217 arrivals at 10.02 minutes or later, and the 117 with no completion by Agent 3 that day, were not started by him.
- The documents say Agent 3 goes back to the back office at once. That contradicts the data. Following the standing note, I recorded this as a decision taken under the note, in `conversation.md`.

**What I changed in the System description**
- After a call ends with nobody waiting, Agent 3 stays on the phones, free, for 10 minutes. He returns to the back office at the end of that period, unless a caller has started with him before then.
- The return is a timed event. At the same instant, it is processed with the service ends, before arrivals. This order is my choice.
- The join at 4 or more waiting is unchanged. The data confirms it: all 44 such arrivals with Agent 3 in the back office joined.

**Open points**
- The exact window is bracketed at 9.72 to 10.02 minutes. I used 10; the next report should confirm it.
- The rule is inferred from the data only. The event log does not record the return to the back office, so the 10-minute timing cannot be checked directly.
- Part 2 needs re-running once Part 1 is clean.

**Files**
- `collector/spec/round2.md`: the description, the changes and the open questions.
- The builder's `## System description` section now holds the round 2 text. I checked that nothing else in its instruction file changed.
- `collector/log.md` and `collector/conversation.md` hold the evidence and the decision record.
- `collector/tmp/r2_arrivals.py` is the analysis script.

DESCRIPTION READY: round 2