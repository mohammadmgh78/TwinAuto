The collector changed the dispatch rule, so I updated the model. Everything else matched.

**Files read since my last message:** `CLAUDE.md` (from disk). No data files were read this round. I also edited `sim/simulator.py` and `tmp/debug_sim.py`.

**CLAUDE.md comparison**
- **Changed:** Dispatch rule 1 (lines 50–52). It is now `w(S*) ≥ 5 − 0.5·n_S`, where `n_S` is the number of Standard customers in the queue at dispatch, including `S*`. The threshold can be zero or negative when `n_S ≥ 10`.
- **Unchanged:** Entities and resources, arrival and start rules (44–46), same-instant ordering (62–67), outputs (71–76), input models 1–3 (80–90), data and interface (92–145). Lines 56 and 58 are reworded but mean what they did before.

**What changed in the code**
- `sim/simulator.py`, `_pick`: counts `n_S` in the queue at dispatch and uses the threshold `5 − 0.5·n_S`. Rules 2 and 3 are unchanged.
- `sim/fit.py` and `sim/params.json`: unchanged. No input model changed, so the fitted parameters still apply.

**Checks** (`tmp/debug_sim.py`, made-up inputs only)
- The earlier dispatch, ordering, window-split, random-run and remaining-service checks all still pass.
- New threshold checks pass:
  - With `n_S = 2` and `S*` waiting 3.5 minutes, the threshold is 4, so the Premium is taken.
  - With `n_S = 2` and `S*` waiting 4.5 minutes, the Standard is taken.
  - With `n_S = 10`, `S*` is taken even with a zero wait.
- I did not compare outputs with the history or `events.csv`.

READY FOR REVIEW