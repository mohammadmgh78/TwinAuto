I re-read CLAUDE.md from disk and compared it with the model. The rules and input models did not change in substance, so the code needed no edits this round. I refitted and re-ran the tests to confirm.

READY FOR REVIEW

**Files read since my previous message:** `CLAUDE.md` (from disk), and `sim/simulator.py` and `sim/fit.py` (via grep). The fit run read `data/history.jsonl`, I read `sim/params.json` back, and I ran `tmp/smoke.py`. I did not open `data/events.csv`.

**Comparison**

- Rule 2, line 59 (`p_E` for periods 0–2; otherwise `p_S`/`p_P` by previous queue customer). Unchanged, and the code already does this: `sim/simulator.py:258-261` (`if period <= 2: p = p_E`, else `p_S if prev_queue_cls == "S" else p_P`).
- Previous queue customer, line 91. Unchanged. `sim/simulator.py:212-218` seeds it from `today['starts']` with wait > 0. Lines 237-238 update it on every queue start in the simulation, including rules 1, 3 and 4.
- Estimation, lines 92–93 (`p_E` from periods 0–2; `p_S`/`p_P` from periods 3–15). Unchanged. `sim/fit.py:202-203` assigns each band decision to group `E` if its period is 0–2, otherwise to its previous-queue-customer group.
- New wording, lines 94–95 (conditional fractions, and the worked example). The code already behaves this way, so there is nothing to change.

**Example.** The example's timing does not run in clock order. Period 2 at minute 20 comes before period 3 at minute 4, but the example lists them the other way round. I implemented the rules as written. The simulator runs in time order, so a period-2 decision always uses `p_E`, and the previous queue customer is always the latest queue start before that decision.

**Refit and tests.** The parameters are unchanged: `p_E` = 0.308 (13 decisions, of which 4 took a Standard), `p_S` = 1.0 (352 of 352), `p_P` = 0.0 (0 of 89). `tmp/smoke.py` passes.