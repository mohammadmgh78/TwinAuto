# Logic fixer log

## Round 1 (report.md: stage 1 failed)

**Fault 1: agent never freed after a call ended (state bookkeeping, 4843 steps).**
- `sim/simulator.py`, departure branch of the event loop: the finished caller was left in `busy[k]` (only its depart time was set to infinity), so the agent stayed "busy" and was never offered callers again.
- Change: the departure now sets `busy[k] = None`.
- Description: no change (the description already says the agent becomes free when the call ends).

**Fault 2: class choice when a Standard caller had waited 2 to 5 minutes (C2, 392 steps).**
- The description's rule 1 (Standard caller waited ≥ 5 minutes is taken) does not match the recorded starts. With a Premium caller waiting, the recorded starts take a Standard caller whose wait is 2 to 5 minutes about 55% of the time, and never when its wait is below 2 minutes. The choice in that range is decided by whether a Standard caller balked in the last 10 minutes: every recorded decision with a Standard wait of 2 to 5 minutes and a Standard balk within the last 10 minutes took a Standard caller, and every one without such a balk took a Premium caller. No surrogate was provided for c2 and none is named in the description, so the rule is taken from the recorded events.
- Change: `dispatch` adds a rule between the old rules 1 and 2: if `S*` has waited ≥ 2 minutes and a Standard caller balked at an instant in [t − 10, t] (earlier balks today, from `state['today']['abandonments']`, plus balks in the window), the agent takes `S*`. Balks are tracked in `s_balk_times`.
- Description: rule 1 is kept; a new rule 2 is added (the later rules are renumbered 3 and 4).

**Counts of the last check (`python check_logic.py`, 2 runs):**

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | 0 |
| C3 which server | 4858 | 0 |
| timing | 9972 | 0 |
| state bookkeeping | 9972 | 0 |

Steps with a mismatch: 0 of 9972.
