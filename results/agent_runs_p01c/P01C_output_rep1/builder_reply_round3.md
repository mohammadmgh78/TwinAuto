I changed one thing: Server 2 now starts a customer when at least **3** are waiting, down from 4. That was the only difference between the new System description and my model.

**Files read since my last message:** `CLAUDE.md`, the System description section (lines 33–65), read again from disk.

### Comparison with the current System description
- **Rule 3 changed.** It now says "Server 2 starts a customer only if it is idle and **at least 3 customers are waiting in the queue**" and "when the queue has fewer than 3 waiting, Server 2 stays idle". My model used 4. In `sim/simulator.py` I changed `S2_THRESHOLD` from 4 to 3 and updated the docstring.
- **Unchanged, so no change to the model:**
  - capacity 8;
  - one first-come-first-served queue, non-preemptive service;
  - Rule 1: balk if the count is 8;
  - Rule 2: Server 1 is checked after each join and after its own departures;
  - when Server 2 is checked (after each join, after the Server 1 check, and after its own departures only), and that it starts at most one customer per check;
  - Rule 4: the order of events at the same instant, and a zero-remaining departure at `t_start`;
  - the output definitions.
- **Input models unchanged:** the Poisson rate per period (16 rates, counting balked arrivals), one pooled lognormal with no shift, and the conditional lognormal for remaining service. `sim/fit.py` and `sim/params.json` are unchanged.

### Debug runs on made-up states, with the new threshold (`tmp/debug.py`)
- **Test 2:** Server 2 starts when the 3rd customer is waiting (t=3). It restarts after its own departures while 3 or more are waiting (t=5, 7 and 9), and stays idle at t≈10.64 when only 2 are waiting. Once the fixed service times ran out, the next one was simulated, as the interface requires.
- **Test 4:** at the same instant, Server 1's departure and restart come first, then Server 2's departure; its check finds 4 waiting, so it starts the next customer before the arrival is processed.
- **Balking test and 2,000 random runs:** both still pass.

READY FOR REVIEW
Summary: Changed the Server 2 overflow threshold from 4 to 3 waiting customers (`S2_THRESHOLD = 3` in `sim/simulator.py`), as the new Rule 3 requires. All other logic and the input models are unchanged.