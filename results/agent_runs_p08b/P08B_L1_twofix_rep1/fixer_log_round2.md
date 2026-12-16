# Logic fixer log

## Round 1 (report.md)

**What was wrong (fixed).** When a call ended, `simulate_period` set the agent's depart time to infinity but kept the finished caller in `busy[k]`. The state at the next event still showed that caller on the agent, and the agent was never offered a caller again. This caused the state-bookkeeping mismatches (4843 steps in report.md).

**What I changed.** `sim/simulator.py`, in the depart branch of the event loop: `busy[dep_k] = None` replaces `busy[dep_k]['depart'] = float('inf')`. The agent is now free after a call ends, as the description already says. No rule in `description.md` changed, so it is not edited.

**Not fixed: which caller is taken (C2).** In 392 of 1367 decisions where a Premium and a Standard caller are both waiting, the recorded agent took the class the model does not. All of them have the oldest Standard caller waiting between 2 and 5 minutes:
- Standard wait below 2 min: the recorded agent always took Premium (the model agrees).
- Standard wait of 5 min or more: always Standard (the model agrees).
- Standard wait from 2 to 5 min: a mix. Standard is taken 392 times and Premium 310 times, almost flat at about 55% Standard across the band. The description's rule 1 (5 minutes) gives Premium in all of these, so it is wrong here.

I tested whether the recorded choice in this band follows any rule from the state: the Premium wait, the queue counts, the other agents' status, time since the last Standard start, the number of Premium starts since the Standard caller arrived, the clock time, the agent, and the caller's service requirement. No single feature or pair of features separates the choices (best pair: 74.5% against a 55.8% base rate). The per-caller check is also not conclusive: the 179 Standard callers that appear both ways are consistent with a per-caller threshold, but the flat choice rate across the band does not fit a uniform patience either. I did not invent a rule to fit the noise (for example a 2-minute threshold would reduce mismatches to 310 by overfitting). The description names no surrogate for c2 and no `surrogates/` folder is present. A surrogate from the validation team, or a rule the builder can identify, is needed for this decision.

**Counts of the last check** (`python check_logic.py`, 1 run; steps 9972):

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | 392 |
| C3 which server | 4858 | 0 |
| timing | 9972 | 0 |
| state bookkeeping | 9972 | 0 |

Steps with a mismatch: 392. Stage 1 does not pass: C2 match is 91.9%, below the 95% threshold.
