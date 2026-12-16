The model is rebuilt for the updated System description. The only difference from the previous build was rule 1, which I've updated. `sim/params.json` did not need refitting, since the input models are unchanged.

**Comparison with the new CLAUDE.md, line by line**
- Lines 39–45 (queue order, wait measured from arrival, non-preemptive service, arrival rule): match the code.
- Lines 47–52 (agent-free rules 2 and 3, idle rule): match the code. Rule 1 (line 48) differed and is changed (below).
- Lines 54–56 (same-instant order): match. Lines 58–62 (outputs, state start and stop): match.
- Lines 66–76 (Poisson arrivals, independence, lognormal service and fit, conditional remaining service, RNG): match. The fit is unchanged.

**What changed**
- `sim/simulator.py`, rule 1: the threshold is now `5 - n_S/2`, where n_S is the number of Standard customers in the queue at time t, counted before the customer is taken. It is checked against the earliest-waiting Standard customer. The old constant threshold of 5 is gone.

**Checks (debugging, on made-up inputs only)**
- `tmp/debug_sim.py` passes, including the earlier hand-built scenario (y = 9.5, 8.5).
- New threshold case: queue [P waited 1 min… S waited 2 min] with one Standard customer gives threshold 4.5. The Standard customer has not waited long enough, so the Premium is taken.
- New threshold case: ten Standard customers plus one Premium gives threshold 0. The earliest Standard is taken.

READY FOR REVIEW

Files read since my previous message: `CLAUDE.md` (re-read from disk). I did not read `data/` this round.