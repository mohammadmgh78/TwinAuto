I rebuilt the model. The only change in the System description is Server 2's threshold, which went from **at least 5 waiting to at least 3**. I updated the simulator to match.

**Files read since my last message:** `CLAUDE.md`, which my existing debug script `tmp/debug.py` loads indirectly through `sim/params.json`.

## Rule-by-rule comparison with the previous version
- **Changed:**
  - Line 55: "Server 2 starts a customer only if it is idle and **at least 3 customers are waiting in the queue**" (was 5).
  - Line 57: "If fewer than 3 are waiting, Server 2 stays idle…" (was 5).
  - Line 63: "Server 2: take the front customer if at least 3 are waiting" (was 5).
- **Unchanged:**
  - Capacity of 8 and balking when 8 are in the system (lines 38, 44–46).
  - Queue served first-come-first-served, and service is never interrupted (lines 39–40).
  - Server 1's start rule and when it is checked (lines 50–51).
  - When Server 2's rule is checked: when Server 2 finishes, and after Server 1's rule when a customer joins (line 56).
  - Order at the same instant (lines 62–66), day structure (line 70) and output definitions (lines 74–76).
- **Input models (lines 80–84):** unchanged. Arrivals are still Poisson with one rate per half-hour period, service times are still lognormal fitted by maximum likelihood, and a customer already in service still draws a total longer than the time already served. `sim/fit.py` and `sim/params.json` stay as they were.

## Changes to the code
- In `sim/simulator.py`, `S2_THRESHOLD` went from 5 to 3. The same constant covers the check when Server 2 finishes and the check when a customer arrives.
- I updated the docstring to say 3.

## Debug runs (made-up inputs only)
- **Burst of arrivals:** Server 2 now starts when the 3rd customer is waiting (at 2.2). After a departure it starts the next customer only when 3 are still waiting (at 22.2). Balking at 8 in the system is unchanged.
- **Full queue with a departure at `t_start`:** after its departure at 9.52, Server 2 stayed idle with only 1 customer waiting, as the rule says.

READY FOR REVIEW
Server 2's start threshold changed from at least 5 to at least 3 customers waiting, both when Server 2 finishes and when a customer arrives. All other logic and the input models are unchanged.