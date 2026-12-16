The rebuilt model passes all the debug checks. Below is the rule-by-rule comparison, followed by what changed.

**Files read in this turn:** `CLAUDE.md` (full, from disk); `sim/simulator.py` (before editing). `tmp/check_sim.py` was read in part to edit the split-run test. Fitting and debug scripts also read `data/history.jsonl` (via `fit()`).

**What changed in the System description, and in the model**

- **Agent 3 can be free on the phones** (lines 39, 58, 69). The old model had only "back office" or "serving", so it returned him to the back office the instant the queue emptied. Now he stays free on the phones for a 10-minute period.
- **Timed return event** (line 54): the return to the back office is a timed event. It is processed with service ends in agent order, before arrivals at the same instant. Implemented in the main loop as `on_return`.
- **Arrival rule 1** (line 58): a free Agent 3 on the phones can take an arriving caller when the queue is empty. Taking a caller cancels his 10-minute period.
- **End of service step 4** (line 69): finishing a call with an empty queue starts a new 10-minute period. If no caller starts with Agent 3 by then, he returns to the back office.
- **Unchanged**: arrival-rule step 3 (join at 4 or more callers), queue discipline, the output definitions (lines 80–83), all three input models (lines 87–89), and the interface. `fit.py` and `params.json` are unchanged, so I did not refit.

**Choices I made**

- **Initial Agent 3 status** is not an explicit input field. I infer it from `today['agents'][2]['last_completion']`. He is free on the phones if he is not serving, his last completion `c` satisfies `c + 10 ≥ t_start`, and he has not started a call since. A return exactly at `t_start` is processed in that run. Without `today` he is treated as in the back office.
- **The return is not written to `events`.** The description limits event types to `arrive`, `start` and `depart`, so the return is processed but not recorded. A harness that needs it will have to infer it from the next period's `today`.
- **Split runs need a correct `today`.** The state returned with `record=True` has no `today`, so a split run must supply it, including each agent's last completion.

**Debug checks (none compare with recorded outputs or events)**

- `tmp/check_timer.py`, all pass: a full lifecycle (timer, cancel by a call, restart, return, rejoin); the inferred free status from `today`, plus the cases of a period already over, a return exactly at `t_start`, and a return before an arrival at the same instant; split runs inside a timer period, which reproduce the whole-period event list exactly; 300 random runs.
- `tmp/check_sim.py`: its deterministic and split-run checks still pass.

READY FOR REVIEW — Agent 3's 10-minute free period and timed return are implemented in `sim/simulator.py`. Initial Agent 3 status is inferred from `today`. The return is processed but not recorded in `events`.