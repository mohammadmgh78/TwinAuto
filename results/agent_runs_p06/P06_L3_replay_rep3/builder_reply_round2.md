The rebuild is done. `CLAUDE.md` changed in the agent-free rule, and I updated the model to match.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/simulator.py` (lines 118–142, to find the selection code). I also edited `tmp/test_logic.py` and re-ran it and `tmp/smoke_and_input_fit.py`.

**What changed (agent-free rule), compared with the previous build:**

1. Step 1 now reads: "let `n_S` be the number of Standard customers in the queue (including `S*`). If `S*` exists and `(w − arrival(S*)) + 0.5 × n_S ≥ 5`, the agent takes `S*`." Previously the test was `w − arrival(S*) ≥ 5`, with no `n_S` term.
2. Step 2 now reads: "the agent takes the Premium customer who arrived earliest (the Premium customer who has waited longest)." Previously it was the latest arrival.
3. Tie-break now reads: "If two waiting customers of the same type have the same arrival time, the one that is earlier in the queue order is taken." Previously, Premium ties went to the later customer in queue order.

**What I checked and found unchanged:** the arrival rule, the departure and arrival ordering at the same instant, the window, recording, outputs, the end-state record, the customers already in the system at `t_start`, fixed arrival lists, the service-requirement logic, and all input models (Premium and Standard Poisson rates per period, exponential service with a single `μ`). The text of those sections matches what I built last round, so `sim/fit.py` and `sim/params.json` are unchanged.

**Code changes:** only `take_next` in `sim/simulator.py`, plus the comment on `S_WAIT_LIMIT`.

**Tests:** all 17 earlier logic checks still pass. I added four checks for the changed rules in `tmp/test_logic.py`:
- The `0.5 × n_S` term is applied: with two waiting Standard customers, an S\* that has waited 4 minutes is taken; with one, the Premium is taken.
- The earliest Premium is taken, not the latest.
- Equal-arrival Premium ties go to the earlier queue position.

All 21 pass. The smoke run still runs. The service-time KS result against the exponential is unchanged from my last report (D = 0.29, a poor fit that I have kept, as the rules require).

READY FOR REVIEW — rebuilt `sim/simulator.py` to match the new agent-free rule (the `0.5 × n_S` term in the S\* test, earliest-arrival Premium selection, and earlier-in-queue tie-break). `sim/fit.py` and `sim/params.json` are unchanged.