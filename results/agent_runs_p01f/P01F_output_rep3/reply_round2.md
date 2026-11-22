I changed one rule: Server 2 now starts the head of the queue when at least **4** customers are waiting, not 5. Everything else is the same as round 1.

**`CLAUDE.md` re-read:** the System description is unchanged from round 1. Compared rule by rule (capacity 8, first-come-first-served, Server 1, Server 2, same-instant order, outputs) and input model by input model (Poisson arrivals with one rate per period, one lognormal for service, truncated draw for a customer already in service), my round-1 model matched it with no differences.

**What the feedback shows** (`feedback/round1.md`; it only has the Part 2 results, no step-replay section):
- **y1 (time in system) is overpredicted** in all three configurations. Mean PIT is 0.30, 0.23 and 0.28 (lines 13, 15, 17).
- **y2 (Server 2 busy fraction) is underpredicted** in all three. Mean PIT is 0.65, 0.69 and 0.71 (lines 14, 16, 18).
- **The cause is the logic, not the inputs.** The importance shares for logic are 0.93 for y1 and 0.89 for y2 (lines 26–27). Arrivals and service score at most 0.09.

**The change.** Customers spending less time in the system while Server 2 is busier means Server 2 starts more readily than the description says. The rule controlling that is the Server 2 threshold:
- **From:** "Server 2 starts … only if Server 2 is idle and at least 5 customers are waiting in the queue."
- **To:** at least **4** customers waiting.
- **What stays the same:** the check is still made only when Server 2 finishes or a customer joins, and the waiting count is still taken after Server 1 has taken its customer.
- **Where:** `sim/simulator.py`, constant `S2_THRESHOLD`.

**Why 4 and not lower.** I ran my model alone at thresholds 5, 4, 3 and 2, on full simulated days from an empty start, with no comparison to the history (`tmp/sens_threshold.py`). Each step down lowers average y1 by about 0.5 minutes and raises y2, which is the direction the feedback asks for. The feedback says which way to move but not how far, so I made the smallest change that fits it. If the next round still shows the same bias, the threshold may need to go lower.

**Other checks:**
- A made-up test confirms Server 2 now starts at the moment the 4th customer joins the queue.
- The sensitivity script first gave negative y1 values. That was a mistake in the script (it didn't shift carried-over arrival times by −30), not in the simulator; I fixed the script and reran it.
- The input models and `fit.py` are unchanged, since the feedback gives no reason to change them.

**Files read since my last message:** `feedback/round1.md`, `CLAUDE.md`.

READY FOR REVIEW
Round 2: the Server 2 start threshold is lowered from "at least 5 waiting" to "at least 4 waiting", because every configuration showed y1 overpredicted and y2 underpredicted with almost all of the importance on logic (feedback/round1.md lines 13–18 and 26–27). No other changes.