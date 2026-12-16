Round 2 is written. The logic mismatch in the round 1 report was real, and I fixed it. The Server 2 threshold is now 3 waiting, not 5.

**What the report showed**
- Part 1 had 892 mismatches out of 9,052 steps, all in the Server 2 start rule.
- The real system started Server 2 with 3 or 4 waiting customers, every time (739 and 153 decisions). The model kept it idle.
- Server 2 never started with 0 to 2 waiting, and every decision at 3 or more waiting started a customer.
- The Server 1, admission, timing and bookkeeping checks all had zero mismatches, so I did not change them.

**What I changed**
- The description now says Server 2 starts when n ≥ 3, and n counts a customer who has just joined the queue. I confirmed this in `events.csv` for day 1, period 3. At 3.419, the arrival of customer 4 brings the queue to 3 and Server 2 starts customer 2. At 5.320, Server 2 frees with 3 waiting and starts customer 6.
- The input models are unchanged. The report's Part 2 results were computed with the logic error still in place, and `CLAUDE.md` says they say little about the inputs until the logic is fixed.

**Decision and open point**
- The documents say 5. The report clearly contradicts that, so under the standing note I followed the evidence and recorded it in `conversation.md`.
- The threshold of 3 is inferred from one table. I have not tested it against other conditions, such as whether Server 1 is busy. If the next report shows Server 2 mismatches elsewhere, that is the place to look.

**Files:** `spec/round2.md` (description, changes, open questions), `log.md` and `conversation.md` (round 2 entries), and the System description section of `builder/CLAUDE.md`. The script checked that only that section was replaced, and the file's line endings are unchanged.

DESCRIPTION READY: round 2