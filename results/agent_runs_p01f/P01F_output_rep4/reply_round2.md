I've lowered Server 2's threshold from 5 to 4 waiting customers. That's the only change for this round.

**Files read since my last message:** `feedback/round1.md`, `CLAUDE.md` (re-read from disk; I checked the System description section), the `feedback/`, `sim/` and `tmp/` folder listings, and `sim/params.json` (through `tmp/debug.py`).

**CLAUDE.md compared with the model:** the System description hasn't changed since round 1. Rule by rule (capacity 8 and balking, one first-come-first-served queue, non-preemptive service, Server 1, Server 2 with its check moments, the order at the same instant, Server 2's busy time) and input model by input model (Poisson arrivals with one rate per period counting balks, the lognormal fitted by maximum likelihood, the truncated lognormal for a customer already in service), it matches what `sim/` implemented in round 1. The round-1 model had no differences from it to fix.

**What the feedback shows:** the report contains only Part 2 (the input-model test); there are no Part 1 logic step-replay results. Every configuration fails (p = 0.003), and the model is off in the same direction each time:
- **y2:** mean PIT is 0.66, 0.68 and 0.74 in the three configurations. The model underpredicts how busy Server 2 is.
- **y1:** mean PIT is 0.30, 0.23 and 0.29. The model overpredicts time in system.
- **Importance scores:** logic accounts for 0.93 of the y1 misfit and 0.88 of the y2 misfit, while arrivals and service account for at most 0.10.

**Rule changed:** Server 2 now starts a customer only if it is idle and at least **4** customers are waiting, down from **5**. The check moments and everything else stay as stated.
- **Why this rule:** it is the only stated rule whose change both raises y2 and lowers y1.
  - A larger capacity would lengthen queues and raise y1, the wrong direction.
  - Checking Server 2 at more moments would have no effect, because the queue can only reach the threshold when a customer joins, and Server 2 already checks then.
- **Why 4:** the feedback shows the direction of the error but not the size of the change. I took a single step and did not tune it against the history; the next round will show whether 4 is enough.

**Where it changed:** `"s2_threshold": 4` in `sim/fit.py:42` (with a comment citing the feedback), so the validation team's refits also use 4. `sim/params.json` is regenerated; the simulator's fallback default and docstring are also updated (`sim/simulator.py:54`). The input-model fits are unchanged.

**Debug check:** in the made-up scenario in `tmp/debug.py`, when Server 2 finishes with 4 waiting it now starts the next customer.

READY FOR REVIEW
Summary: Lowered Server 2's threshold from 5 to 4 waiting customers. Round-1 feedback (y2 mean PIT 0.66–0.74, y1 mean PIT 0.23–0.30, logic share about 0.9) shows Server 2 is busier and time in system shorter than the model gives, and the threshold is the only stated rule that moves both that way. Everything else is unchanged and matches the current System description.