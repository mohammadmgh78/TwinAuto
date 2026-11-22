I changed one rule: Server 2 now starts at **3 or more waiting customers instead of 5**. The 3 is a guess, not a value I could estimate, and the next report should show whether it is too low or too high.

**Files read since my last message:** `feedback/round1.md`, `CLAUDE.md` (all of it, read again from disk).

## CLAUDE.md compared with the model
The System description has not changed since round 1. I checked each rule and input model against what `sim/` implements, and every one matched:
- capacity of 8 with balking
- one first-come-first-served queue, no interruption of service
- Server 1 starts whenever it is idle and the queue is not empty
- Server 2: "at least **5** customers are waiting in the queue", checked only "(a) when Server 2 finishes a service, and (b) whenever a customer joins the queue"
- same-instant order: departures, then arrivals, then Server 1 starts, then Server 2 starts
- a separate Poisson rate per period, fitted on all arrivals including balked ones
- one lognormal for service, fitted by maximum likelihood
- the conditional draw for a customer already in service

So the only change this round comes from the feedback.

## The change
- **Rule:** Server 2 needs at least 5 customers waiting before it starts (System description line 49).
- **Now:** at least **3** waiting, still counted after Server 1 has taken its customer. The triggers (Server 2 finishing, a customer joining) and the rest of the logic are unchanged. The edit is `S2_THRESHOLD` in `sim/simulator.py`.

**Why, from `feedback/round1.md`:**
- Lines 14, 16 and 18: the mean PIT for y2 is 0.66, 0.68 and 0.74, so in all three setups the real Server 2 is busy more than the model predicts.
- Lines 13, 15 and 17: the mean PIT for y1 is 0.30, 0.23 and 0.29, so the model predicts longer times in the system than the real ones.
- Lines 26–27: logic carries 0.93 of the importance for y1 and 0.88 for y2. Service (0.07, 0.02) and arrivals (0.00, 0.10) count for little.

Lowering the threshold is the only change to a stated rule that both raises y2 and lowers y1:
- A larger capacity would raise y1, and a smaller one would lower y2.
- The rule on when Server 2 checks hardly matters, because the queue only grows when a customer joins.

**How sure I am:** the direction comes from the feedback; the exact value does not. The report has no Part 1 (the step-by-step logic replay), which would show the real rule. I may not use the event log to work it out, so I chose 3 as a middle step:
- If the next round shows y2 now over-predicted (mean PIT below 0.5), the true threshold is 4.
- If y2 is still under-predicted, it is 1–2.

The Part 1 results would settle it directly, if the validation team can include them.

**Unchanged:** the input models and their parameters (`sim/fit.py`, `sim/params.json`). Arrivals carry little weight in the report, and I kept the stated families.

**Debug check:** I ran one made-up case. When Server 2 finished with 3 waiting, it took the next customer at once. When it finished with 2 waiting, it stayed idle. The events and end state were recorded correctly.

READY FOR REVIEW
Summary: Server 2's start threshold is lowered from 5 to 3 waiting customers, because round 1 showed y2 under-predicted and y1 over-predicted, mostly due to logic. The value 3 is a midpoint guess for the next round to confirm or correct. Everything else is unchanged; CLAUDE.md is the same as in round 1.