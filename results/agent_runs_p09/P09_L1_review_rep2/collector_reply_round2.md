Round 2 is written. The report's two problems were both confirmed in the data, so I changed the description for each.

**Problem 1: Agent 3 leaves the phones too early.** I reproduced the report's numbers from `events.csv`. Of 350 arrivals that found Agents 1 and 2 busy with nobody waiting, 133 went to Agent 3, all within 9.72 minutes of its last completion. The other 217 came at 10.02 minutes or later, and none went to Agent 3 once it was in the back office. The window is therefore somewhere between 9.72 and 10.02 minutes; I used 10.
- **Rule 2(b):** after finishing with nobody waiting, Agent 3 is available on the phones until its completion time plus 10 minutes, then goes to the back office.
- **Rule 3 (new):** sets Agent 3's status at the start of a partial window from the state given.
- **Rule 5:** the expiry is processed after completions and before arrivals at the same instant.

**Problem 2: Agent 3's calls are longer.** Agents 1 and 2 have log-mean 0.992 and 0.989 (Welch p = 0.88, so they are the same). Agent 3 has log-mean 1.690 (t = 30.6), with a similar spread.
- Agents 1 and 2 now share one lognormal. Agent 3 has its own lognormal, with its own parameters.
- Both are still lognormal, and the Input models section now says which group each call uses.

**Problem 3** is the output mismatch. The report attributes it to problems 1 and 2, and I made no separate change for it.

**Decisions taken under the decision maker's note.** Both changes contradict what `user_prompt.md` said, so I followed the evidence and recorded both in `conversation.md`:
1. Agent 3 stays on the phones for 10 minutes after finishing with nobody waiting.
2. Agent 3 has its own lognormal service distribution.

**Open questions**, carried on for the decision maker:
- The order of simultaneous events. I chose completions, then expiry, then arrivals.
- Whether the per-period arrival rate is the same on every day.
- The exact length of Agent 3's window. The data only bound it between 9.72 and 10.02 minutes.

The description is saved in `spec/round2.md`, with the changes, the decisions and their evidence in `log.md` and `conversation.md`. I checked the builder's section headings after the edits. Only the System description section was changed.

I read `tmp/` only through my own script, and I did not open anything else in the builder folder.

DESCRIPTION READY: round 2