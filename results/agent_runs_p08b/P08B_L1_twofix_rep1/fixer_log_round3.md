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

## Round 2 (report.md, surrogate for c2)

**What was wrong.** The class taken in dispatch came from the description's rules 1–3 (Standard caller who has waited 5 minutes, otherwise Premium, otherwise Standard). For the 2–5 minute band of Standard waits, the recorded agents' choice is not a function of that rule (report round 1 showed the Standard take rate is about 55% flat across the band). The description names no rule for this decision, and the validation team now provides a surrogate for `c2` in `surrogates/`, which replaces that class choice.

**What I changed.**
- `sim/surrogates/` : copied `surrogate.py`, `surrogate.json` and `__init__.py` from `surrogates/`, unmodified.
- `sim/simulator.py`:
  - imports `surrogates.surrogate as sg` from `sim/` (loaded once at import); removed the unused `_STANDARD_PATIENCE` constant.
  - `simulate_period` keeps `day = sg.Day(state['today'])`; `day.start(t, server, id, t - q)` at each start, `day.complete(t, server, id, total)` at each call end, `day.arrive` at each arrival and `day.arrive` + `day.abandon` at each balk.
  - dispatch: for each free agent in order 1, 2, 3, the class is `sg.which_class({'queue': queue}, servers, day, t, k+1)`; within that class the caller who has waited longest (earliest arrival, ties by lower id) is taken. The 5-minute rule and rules 2/3 are gone.
  - c1 (start or wait), timing, bookkeeping, and the round-1 depart fix are unchanged. `fit.py`, `params.json` and the input models are unchanged.
- `description.md`: only the dispatch rules (the class rule and the within-class rule) are rewritten to say what the code now does. Input models, other sections and "Changes from the previous version" are untouched.

**Remaining mismatches (not removed).** The last check has 12 C2 mismatches. Each one is a class disagreement by the surrogate (recorded class ≠ `which_class` output). In every same-class case the model takes the longest-waiting caller of the class, as the description says, so no logic fault remains. Those 12 are residual surrogate error (the surrogate is 98.8% on held-out days), which I may not change.

**Counts of the last check** (`python check_logic.py`, run 2 of at most 10; steps 9972):

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | 12 |
| C3 which server | 4858 | 0 |
| timing | 9972 | 0 |
| state bookkeeping | 9972 | 0 |

Steps with a mismatch: 12 (all C2, all class-level, surrogate). Stage 1 passes: C2 99.75% against the 95% threshold; no errors.
