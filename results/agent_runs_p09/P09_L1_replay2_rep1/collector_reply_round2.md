Round 2 is written and in the builder's instructions. I made two changes, both on the report's evidence, under the decision maker's standing note. Both are recorded in `conversation.md` and `log.md`.

**What the round 1 report showed**
- **Part 1, start-or-wait:** 133 mismatches, all in the state "one caller waiting, only Agent 3 free". The real system had Agent 3 take the caller in every case within 10 minutes of his last completion. The model sent him back to the back office at once.
- **Part 3, service streams:** all three rejected. Recorded mean service was 3.04 min for Agent 1, 3.03 for Agent 2 and 6.09 for Agent 3. The model used one pooled lognormal and gave about 3.4 for every agent.
- **Part 2:** rejected, but Parts 1 and 3 were not clean, so I did not use it to change anything.

**What I changed**
1. **Agent 3 idle window:** after a completion that leaves nobody waiting, Agent 3 stays on the phones, free, for 10 minutes. He takes any caller who arrives in that time while Agents 1 and 2 are busy. At 10 minutes, if he has not started a call, he returns to the back office. I checked the event log directly: 133 of 133 cases under 10 minutes were starts by Agent 3, and the cut falls between 9.5 and 10 minutes.
2. **Service:** Agents 1 and 2 share one lognormal. Agent 3 has his own.

**Open, not acted on**
- In the event log, Agent 3 started a caller 10 minutes or more after his last completion in 12 of 204 cases. The round 1 model already matched those cells, so I added no rule for them. Please ask the decision maker whether a second rule explains them.
- The same-instant order (completions before arrivals) and the residual-service rule for a call in progress are still my assumptions from round 1.

**Files**
- `builder/CLAUDE.md`: only the System description body changed. I checked the headings and line endings after the edit.
- `collector/spec/round2.md`: the description, the changes with their evidence, and the open questions.
- `collector/tmp/`: three short diagnostic scripts (`diag_r2.py`, `diag_r2b.py`, `diag_r2c.py`), all run on events.csv only. I did not open the builder's folder or the validation team's folder.

DESCRIPTION READY: round 2