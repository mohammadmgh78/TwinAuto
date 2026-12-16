I re-read `CLAUDE.md` and found one change: Server 2's threshold dropped again, from 4 waiting customers to 3. I changed the model to match; nothing else in the description is different.

**Files read since my last message:** `CLAUDE.md` (all of it, lines 1–143), `sim/params.json` (loaded by the refit check).

## What changed
The three lines that changed in the description:
- Line 52: "Server 2 starts the front customer only if Server 2 is idle and **at least 3 customers are waiting**"
- Line 55: "2. right after Server 2 finishes a service (… it starts the front customer if 3 or more are waiting …)"
- Line 63: "Server 2: start the front customer if at least 3 are waiting"

**Update in `sim/simulator.py`:** `S2_THRESHOLD = 4` is now `3`, and I updated the docstring to match. Both places the rule is checked use that constant, and no other hard-coded 4 or 5 is left in the file.

## What did not change
Everything else in the description is word for word the same as last round:
- capacity 8 and balking;
- one first-come-first-served queue;
- Server 1's start rule;
- the two moments when Server 2's rule is checked, one customer per check;
- non-preemptive service drawn at start;
- the same-instant order;
- the definitions of `y1`, `y2` and `n_balk`;
- per-period Poisson arrival rates and the pooled lognormal for service times, including the conditional draw;
- the interface.

Refitting gives exactly the parameters in `sim/params.json`, so `sim/fit.py` and `sim/params.json` are unchanged.

## Debug runs (made-up states)
- **New threshold:** with Server 1 busy, Server 2 started at t=3, when the 3rd customer was waiting. At t=6 it finished and immediately started the next customer because 4 were waiting.
- **Same-instant ties:** at t=10 the order was Server 1's departure and start, then Server 2's departure and start (5 were still waiting), then the arrival.
- **Unchanged checks:** balking at 8, recording, and splitting a window into two runs (same events, end state and `y2` as one run) all still work.

READY FOR REVIEW
I lowered Server 2's start threshold from at least 4 waiting to at least 3 (`S2_THRESHOLD = 3` in `sim/simulator.py`). This applies at both moments the rule is checked: after an admission and after a Server 2 departure. Everything else in the description, the input models and the fitted parameters is unchanged.