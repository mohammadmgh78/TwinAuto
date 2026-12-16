I re-read `CLAUDE.md` and found one change: Server 2's threshold dropped from 5 waiting customers to 4. I changed the model to match; nothing else in the description is different.

**Files read since my last message:** `CLAUDE.md` (all of it, lines 1–143), `sim/params.json` (loaded by the refit check).

## What changed
The three lines that changed in the description:
- Line 52: "Server 2 starts the front customer only if Server 2 is idle and **at least 4 customers are waiting**"
- Line 55: "2. right after Server 2 finishes a service (… it starts the front customer if 4 or more are waiting …)"
- Line 63: "Server 2: start the front customer if at least 4 are waiting"

**Update in `sim/simulator.py`:** `S2_THRESHOLD = 5` is now `4`, and I updated the docstring to match. Both places the rule is checked, after an admission and after a Server 2 departure, use that constant, and no other hard-coded 5 is left in the file.

## What did not change
Everything else in the description is word for word what the model already implements:
- capacity 8 and balking;
- one first-come-first-served queue;
- Server 1's start rule;
- the two moments when Server 2's rule is checked, one customer per check;
- non-preemptive service drawn at start;
- the same-instant order;
- the definitions of `y1`, `y2` and `n_balk`;
- per-period Poisson arrival rates and the pooled lognormal for service times, including the conditional draw;
- the interface.

Refitting gives exactly the parameters already in `sim/params.json`, so `sim/fit.py` and `sim/params.json` are unchanged.

## Debug runs (made-up states)
- **New threshold:** Server 2 started at t=4, when the 4th customer was waiting. At t=7 it finished and immediately started the next customer because 5 were waiting.
- **Same-instant ties:** after Server 1's departure and start, 5 were left waiting, so Server 2 started one after its own departure. Then the arrival at the same instant was processed.
- **Unchanged checks:** balking at 8, recording, and splitting a window into two runs (same events, end state and `y2` as one run) all still work.

READY FOR REVIEW
I lowered Server 2's start threshold from at least 5 waiting to at least 4 (`S2_THRESHOLD = 4` in `sim/simulator.py`). This applies at both moments the rule is checked: after an admission and after a Server 2 departure. Everything else in the description, the input models and the fitted parameters is unchanged.