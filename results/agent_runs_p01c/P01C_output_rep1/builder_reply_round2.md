I changed one thing: Server 2 now starts a customer when at least **4** are waiting, down from 5. That was the only difference between the new System description and my model.

**Files read since my last message:** `CLAUDE.md`, the System description section (lines 33–65), read again from disk.

### Comparison with the current System description
- **Rule 3 changed.** It now says "Server 2 starts a customer only if it is idle and **at least 4 customers are waiting in the queue**" and "when the queue has fewer than 4 waiting, Server 2 stays idle". My model used 5. In `sim/simulator.py` I changed `S2_THRESHOLD` from 5 to 4 and updated the docstring to match.
- **Unchanged and already implemented:**
  - capacity 8;
  - one first-come-first-served queue, non-preemptive service;
  - Rule 1: balk if the count is 8;
  - Rule 2: Server 1 is checked after each join and after its own departures;
  - when Server 2 is checked (after each join, after the Server 1 check, and after its own departures only), and that it starts at most one customer per check;
  - Rule 4: the order of events at the same instant, and a zero-remaining departure at `t_start`;
  - the output definitions.
- **Input models unchanged:** the Poisson rate per period (16 rates, counting balked arrivals), one pooled lognormal with no shift, and the conditional lognormal for remaining service. I left `sim/fit.py` and `sim/params.json` as they were.

### Debug runs on made-up states, with the new threshold (`tmp/debug.py`)
- **Test 2:** Server 2 starts when the 4th customer is waiting (t=4). It restarts after its own departures while 4 are still waiting (t=6 and t=8), and stays idle at t=10 when only 3 are waiting.
- **Test 4:** at the same instant, Server 1's departure and restart come first, then Server 2's departure. Its check finds 4 waiting, so it starts the next customer before the arrival at that time is processed.
- **Balking test and 2,000 random runs:** both still pass.

READY FOR REVIEW
Summary: Changed the Server 2 overflow threshold from 5 to 4 waiting customers (`S2_THRESHOLD = 4` in `sim/simulator.py`), as the new Rule 3 requires. All other logic and the input models are unchanged.