Round 2 is not ready. I have not written a new System description, so the builder's file is unchanged and there is no `DESCRIPTION READY: round 2` line.

**What the report raises:** Problem 1 says the model starts picks too early. In the real data, an idle picker still waits about 6 minutes after an order arrives. The prompt's rule ("a free picker starts the longest-waiting order as soon as there is one") is contradicted by the recorded data, so under the decision maker's note I am correcting it on the evidence.

**What the data show so far (1,594 orders, days 1–15):**
- No pick start has a wait of 0.
- 746 starts have a wait of exactly 6.0 minutes.
- Every pick start falls on one of four event times: an arrival (339), a pick end (463), a pack end (30), or the order's own arrival plus 6 minutes (746).
- Some starts are triggered by another order's arrival before the 6-minute mark. Order 7 (arrives 41.35) starts at 43.17, which is order 9's arrival time, although picker 1 was free from 41.82.

**What is missing:** I have not found the exact eligibility rule. "Arrival plus 6" does not explain the early starts like order 7. The next check is whether the pack-queue gate (4 or more waiting) explains the blocked cases around 41.82 and 43.17.

**Why I stopped:** I have used the three-script allowance for this round. I did not write a description that I could not verify, because the builder would implement it exactly. The findings are recorded in `log.md`, under "Round 2".

**Decision needed:** None from you. Next session I can run the pack-gate check and then write the round 2 description, or, if you prefer, I can give the builder the 6-minute lag rule as a partial fix now and say plainly that it does not explain the early starts.