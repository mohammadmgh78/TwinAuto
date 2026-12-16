The model is partly fixed. Timing, state bookkeeping, C1 and C3 now match the recorded events, but stage 1 still fails on C2 (which caller is taken), and I have not added a rule to cover it.

**Fixed:** When a call ended, the code set the agent's end time to infinity but left the agent marked busy, so it never became free again. In `sim/simulator.py` the depart branch now sets `busy[dep_k] = None`. This cleared the 4843 state-bookkeeping mismatches. `description.md` is unchanged because this was a bug in following the rule, not a change to the rule.

**Last check (`check_logic.py`, one run after the fix):**
- C1 start or wait: 0 of 4858 mismatches
- C2 which caller: 392 of 4858 mismatches (91.9% matching; stage 1 needs 95%)
- C3 which server: 0 of 4858 mismatches
- Timing: 0 of 9972 mismatches
- State bookkeeping: 0 of 9972 mismatches
- Errors: none reported

**What is stuck: C2.** All 392 C2 mismatches come from one case. A Standard caller who has waited 2 to 5 minutes is taken by an agent while a Premium caller is waiting. The description says the Premium caller should be taken, because the Standard caller has not reached 5 minutes. In the recorded events, Standard callers were taken in 392 of the 702 such decisions. Waits under 2 minutes and 5 minutes or more agree with the description.

I checked whether any state or history quantity explains the choice in the 2–5 minute band: the waits, queue counts, agent, trigger, the day's starts and balks, and how often the Standard caller was passed over. None does. The best single cut-off reaches about 74%, and no linear rule does better. Per Standard caller, every Premium-chosen wait comes before every Standard-chosen wait (885 callers, no exceptions). That looks like a per-caller patience that the state does not record.

I did not add a fitted cut-off, because it would be overfitting rather than logic, and there is no surrogate for `c2` in the folder. To get past stage 1, the validation team needs to supply a `c2` surrogate, or confirm the real rule for Standard callers' patience. If you want the model to pass on the current data, I can add a fitted rule, but it would not be a logic rule and would need to be documented as one.

Files read in this turn: `CLAUDE.md`, `report.md`, `description.md`, `sim/simulator.py`, `log.md`, `check/report.md`, and `check/mismatches.csv` (first lines). Scripts in `tmp/` also read `data/events.csv` and `data/history.jsonl`. I ran `check_logic.py` once.

Files changed: `sim/simulator.py` (one line), `log.md` (round 1 entry). Scratch scripts are in `tmp/`.