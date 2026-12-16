# Logic fixer log

## Round 1

**What was wrong (fixed).** When a call ended (`depart`), `simulate_period` set the agent's `depart` time to infinity but left the server marked busy. The agent therefore never became free again, so the state kept showing it as serving a finished caller, and it was never offered a caller after its first call. This caused the state bookkeeping mismatches (4843 of 9972 steps).

**Change in code.** `sim/simulator.py`, in the depart branch of the event loop: `busy[dep_k] = None` replaces `busy[dep_k]['depart'] = float('inf')`. The agent is now free after its call ends and is offered callers by dispatch.

**Change in description.md.** None. This was a bug in how the code followed the rule, not a change of rule.

**Last check (`python check_logic.py`, run 1 after the fix).** Steps: 9972; steps with a mismatch: 392.
- C1 start or wait: 0 of 4858 mismatches.
- C2 which caller: 392 of 4858 mismatches (91.9% matching; stage 1 needs 95%).
- C3 which server: 0 of 4858 mismatches.
- Timing: 0 of 9972 mismatches.
- State bookkeeping: 0 of 9972 mismatches.
- Errors: none reported.

**Open: C2 (not changed).** All 392 C2 mismatches are one case: a Standard caller who has waited 2 to 5 minutes is taken by an agent while a Premium caller waits. The description (rule 1, 5-minute patience, then rule 2) makes the agent take the Premium caller; the recorded events show Standard callers taken in this band in 392 of 702 such decisions. Waits of 0 to 2 minutes and 5 minutes or more agree with the description.
- No single feature separates the choices in the 2–5 minute band: not the Premium wait, the queue counts, the agent, the trigger, the day's starts or balks, or the number of times the Standard caller was passed over. The best threshold on any one feature reaches about 74%, and no linear rule in the two waits does better.
- Per Standard caller, every Premium-chosen wait comes before every Standard-chosen wait (885 callers, no violations). This fits a per-caller patience that is not recorded in the state.
- A rule fitted to these decisions would be an overfit cut-off, not a logic rule, and no surrogate for c2 is provided. I did not add one. Needed to proceed: a surrogate for `c2` from the validation team, or a confirmed rule for the patience of Standard callers.
