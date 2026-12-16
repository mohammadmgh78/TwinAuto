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

## Round 2 (report.md: surrogate for c1 provided)

**What was wrong.** The C1 (start or wait) decision had no rule in the code or the description that the recorded events follow; the report now supplies a start-or-wait surrogate for `c1` in `surrogates/`. The C3 mismatches (49) came from the same steps: the server offered work after a wrong start-or-wait decision took a different job.

**What was changed.**
- `sim/surrogates/` copied from `surrogates/` as it is (`__init__.py`, `surrogate.py`, `surrogate.json`). Not edited.
- `sim/simulator.py`: imports `surrogates.surrogate as sg`; keeps `day = sg.Day(state['today'])`, updated at every arrival, start, completion (and records each start in `day`). At each event or check, free servers 1 to 3 are offered work: a server starts one (chosen by the description's C2 rule) iff `sg.start_now` is True, applying each start before the next server. For each server still free with an eligible waiting job, `sg.next_start` gives a check at `t + d`. Checks are not events and are not recorded; a start made at a check is recorded as a start. Order at one instant: completions, arrivals, then checks.
- C2 (which class) is still the description's rule (type C first, then longest wait). `sg.which_class` is not used: the report provides no `c2` surrogate, and without a `c2` model it returns the alphabetically first class, which is not the rule.
- `description.md`: rewrote the dispatch rule, the start-or-wait rule (new paragraph, surrogate), the same-instant order (checks added after arrivals), and the window sentence on starting at `t_start`. Input models, headings and "Changes from the previous version" are unchanged.
- `sim/fit.py`, `sim/params.json` and the input models were not touched.

**Last check** (`python check_logic.py`, 0 steps with a mismatch, 2518 steps):

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 1523 | 0 |
| C2 which job | 1245 | 0 |
| C3 which server | 1245 | 0 |
| timing | 2518 | 0 |
| state bookkeeping | 2518 | 0 |

Stage 1 is met by every part, so no threshold was raised. Check run count this round: 1 of 10.

