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

## Round 2 (stage 1, C2 which caller)

**What was wrong.** All 392 C2 mismatches were the same case: an agent took a Standard caller whose wait was 2 to 5 minutes while a Premium caller waited. The description's rule 1 (Standard patience 5 minutes) makes the agent take the Premium caller there. Round 1's note ("no single feature separates these decisions") was wrong: the state of the day does separate them. The Standard patience is 2 minutes, not 5, when a Standard caller balked less than 10 minutes earlier. The recorded data agree on every decision: 1367 of 1367 decisions with both classes waiting. The boundaries are sharp: the 2-minute cut-off lies between 1.995 and 2.007 minutes, the 5-minute cut-off between 4.978 and 5.004 minutes, and the 10-minute balk window between 9.966 and 10.039 minutes. Premium balks do not change the patience. The surrogate in `surrogates/` was not used: the rule is now explained by the recorded events, and the description does not name a surrogate.

**Change in code.** `sim/simulator.py`:
- Read the last balk of a Standard caller from `state['today']['abandonments']` at the start of the period, and update it at every balk in the window.
- In dispatch, rule 1 uses patience 2 minutes if the last Standard balk was less than 10 minutes before the current instant, else 5 minutes.

**Change in description.md.** Rule 1 of *Dispatch* now gives the patience as 5 minutes, or 2 minutes after a Standard balk within the last 10 minutes. Nothing else changed.

**Last check (`python check_logic.py`).** Steps: 9972; steps with a mismatch: 0.
- C1 start or wait: 0 of 4858 mismatches.
- C2 which caller: 0 of 4858 mismatches.
- C3 which server: 0 of 4858 mismatches.
- Timing: 0 of 9972 mismatches.
- State bookkeeping: 0 of 9972 mismatches.
- Errors: none reported.
