Round 2 is ready. The only logic change is the Server 2 start threshold, from 5 waiting to 3.

**What the report showed:** Part 1 had 892 mismatches, all at Server 2. Server 2 started customers with 3 or 4 waiting in the real system (739 and 153 cases), and the model did not. Server 2 never started with 0 to 2 waiting, and 5 and 6 waiting already matched. I checked two cited cases in `events.csv`: at 3.419 on day 1, period 3, customer 4 makes 3 waiting and Server 2 starts customer 2; at 5.320, Server 2 frees with 3 waiting and starts customer 6. Both agree with a threshold of 3.

**Decision under the note:** `user_prompt.md` says 5, and the evidence contradicts it, so I changed the description to 3. The decision maker should check this when they return. If they want 5, I'll revert it on their word.

**What I did not change:**
- Input models. Part 2's W values and mean PIT were computed while the logic was wrong, so they mix logic and input errors. I'll revisit them once Part 1 is clean.
- L1, L2, L3, timing and bookkeeping. The report shows no mismatches there.

**Files:**
- Builder `CLAUDE.md`: only the threshold in `## System description` changed. The section headings are intact and line endings are preserved.
- `spec/round2.md`: the description, changes, and open questions.
- `log.md` and `conversation.md`: round 2 entries.

DESCRIPTION READY: round 2