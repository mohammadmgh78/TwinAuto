# Logic fixer log

## Round 1 (after step replay of the model in sim/)

**What was wrong.** In `sim/simulator.py`, `simulate_period`, a repair that finished was appended back to the queue (`shop.queue.append(...)` in the completion branch), so every finished job waited again and could be started a second time. This is contrary to the description (a job leaves the shop when its repair ends). It caused the state bookkeeping mismatches (1220 of 2518 steps) and some C1/C3 mismatches.

**What was changed.** Removed the re-queuing of the finished job in the completion branch. Nothing else in the code was changed. `description.md` was not changed: the rule was already stated correctly; only the code did not follow it. `sim/fit.py`, `sim/params.json` and the input models were not touched.

**Last check** (`python check_logic.py`, after the change above):

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | 281 (81.5% agree; threshold 95%) |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | 49 (96.1% agree) |
| timing | 2518 | 0 |
| state bookkeeping | 2518 | 0 |

**Open problem (not fixed).** C1 still does not match the recorded events, and I did not find a rule for it in the description. In the recorded data a technician that is free and has a job it can serve waiting often does not start it at once. Instead it starts it exactly 15.0 minutes later (about 47 such delayed starts in days 1–15). Immediate starts are still the majority (about 1245 starts in total), so the condition that separates the two cases is not identified. Checked and ruled out as the condition: the candidate job's own waiting time, the type of the candidate job, whether a type-C job is waiting, the queue length, and the busy/free state of the other technicians. The 49 C3 mismatches all occur in steps that also have a C1 mismatch, so they should clear when C1 is explained. No surrogate is provided in `surrogates/`, so the validation team needs to supply one for C1 or give the rule.

