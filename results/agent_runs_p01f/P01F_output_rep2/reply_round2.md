I made one change for round 2: Server 2 now starts when **at least 3** customers are waiting, instead of the stated 5. The value 3 is my guess. The feedback says the Server 2 rule is off, but not by how much.

**What changed:** in `sim/simulator.py`, `S2_THRESHOLD` went from 5 to 3. Everything else about Server 2 stays as stated: the 3 still include the customer it would take, customers in service still don't count, and it still checks only when a customer joins the queue or when it finishes a service. The input models and `fit.py` are unchanged, and so is `params.json`.

**Why, from `feedback/round1.md`:**
- **Lines 26–27 (importance scores):** the logic accounts for 0.93 of the error in `y1` and 0.90 in `y2`. The arrival and service models account for little (at most 0.09).
- **Lines 14, 16, 18:** mean PIT for `y2` is 0.64, 0.67 and 0.75, so the real Server 2 is busy more than the model predicts.
- **Lines 13, 15, 17:** mean PIT for `y1` is 0.30, 0.23 and 0.28, so the model overpredicts time in system.
- In all six rows, W is 3–6 times the "95% if correct" value, so the gaps are large.

Both effects match an overflow server that starts more readily. Of the stated rules, only the threshold can make Server 2 start more often. With the stated rules it can never sit idle while enough customers are waiting, so changing when it checks would make no difference. The feedback doesn't mention admission or balking, so I left capacity 8 alone.

**Uncertainty:** round 1 had no Part 1 (step replay) section, so the feedback doesn't name the Server 2 rule directly or give its true threshold. I didn't estimate it from the event log or the recorded outputs, because the rules forbid that. If round 2 shows Server 2 is now overused (mean PIT for `y2` below 0.5), the real threshold is likely 4. If it is still underused, it's lower than 3.

**System description check:** I re-read CLAUDE.md lines 35–66 (entities and capacity, queue discipline, Server 1, Server 2, order of processing, outputs, all three input models). They match round 1 word for word, including "at least 5 customers are waiting in the queue at that moment", so the description itself requires no update.

**Debug run (made-up burst of arrivals, `tmp/debug.py`):** Server 2 now starts when the 3rd customer is waiting. After each completion it restarts whenever 3 or more are still waiting, and the 9th and 10th arrivals still balk. I did not compare the outputs with the history.

**Files read since my previous message:** `feedback/round1.md`, `CLAUDE.md` (lines 33–67, the System description). I ran `tmp/debug.py` but didn't open any other file.

READY FOR REVIEW
Round 2: Server 2's start threshold lowered from 5 to 3 waiting customers, a guess based on round 1 showing Server 2 busier and time in system shorter than the model predicts. All other logic and the input models (Poisson arrivals with one rate per period, one lognormal service time) are unchanged.