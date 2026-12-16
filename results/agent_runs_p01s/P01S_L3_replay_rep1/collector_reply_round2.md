Round 2 is written. The validation report showed three logic mismatches, and I changed the System description to match the evidence. The decision maker was unavailable, so I followed the standing note and recorded each change in `conversation.md`.

**Changes to the System description**
1. **Capacity 7 → 8.** The real system admitted all 162 arrivals that found 7 in the system and none of the 114 that found 8. The model balked at 7 in the system, so it disagreed with the real system at 7.
2. **Server 2 takes the head of the queue, not the tail.** All 179 Server 2 mismatches were cases where the model took the most recent joiner. I checked the cited events in `events.csv`. For example, on day 1 period 4 at 5.385, Server 2 started customer 3 (arrived 3.19), not customer 7 (arrived 4.01).
3. **Server 2 starts at 3 waiting, not 5.** Server 2 started in all 739 decisions with 3 waiting and all 153 with 4. It started in none of the decisions with 0 to 2 waiting. The count includes a customer who joins at that moment.

Server 1's rule, timing and bookkeeping had no mismatches, so I left them unchanged. I also kept the input families. Part 2 is dominated by logic (0.91–0.93 of importance), so it says little about the inputs until the logic matches.

**Files**
- `builder/CLAUDE.md`: only the System description body changed. I read it back and checked that its headings are unchanged. The section matches `collector/spec/round2.md` exactly.
- `collector/spec/round2.md`: the description, the changes with their evidence, and the open questions.
- `collector/log.md` and `collector/conversation.md`: the decisions, their sources, and confidence levels.

**Still open for the decision maker**
- Confirm the three changes, since they contradict `user_prompt.md`.
- Confirm the order of simultaneous events. The examples fit it, but no tie was tested directly.
- Confirm whether service should vary by period.

DESCRIPTION READY: round 2