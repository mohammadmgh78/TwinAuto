Round 2 is ready. The round 1 report showed two rules that contradicted what the decision maker stated, and I changed both on the report's evidence, as the decision maker's note allows.

**Changes to the System description**
- **Capacity 6 → 8 in the system.** The admission table shows the real system admitted customers at 6 and 7 in the system (210 and 162 decisions) and the model refused all of them, giving 372 mismatches. At 8 in the system the real system admitted none. I checked the cited example (day 1, period 4) in `events.csv`: customers 6 and 7 are admitted and 8 onwards balk.
- **Server 2 starts at 3 waiting, not 5.** The Server 2 table shows the real system started at 3 and 4 waiting (739 and 153 decisions) and the model never did, giving 892 mismatches. At 0–2 waiting the real Server 2 never started. The cited examples (day 1, period 3) fit this threshold when the customer who has just joined the queue is counted.

**Kept unchanged**
- Server 1, queue order, timing and bookkeeping had no mismatches. They were only checked where the other decisions matched, so they will be re-checked in round 2.
- The service family (exponential) and the arrival family (Poisson, one rate per period) stay. Part 2 errors are dominated by logic (importance 0.83 for y1 and 0.96 for y2), and the report says it tells us little about the inputs until the logic is clean. The service family is still an open question: the recorded service CV is about 0.57, not 1.

**Files**
- The builder's System description is updated. I checked that it matches `spec/round2.md` exactly, and the headings are unchanged.
- `spec/round2.md`: the description, the changes and the open questions.
- `log.md` and `conversation.md`: the round 2 entries, marked as taken under the note.

The decision maker should confirm both rule changes when they return.

DESCRIPTION READY: round 2