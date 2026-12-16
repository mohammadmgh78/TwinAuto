The model is rebuilt for the new *Input models* wording. Agent 3 now has his own lognormal service distribution, separate from Agents 1 and 2. All other rules are unchanged.

**Files read in this turn:** `CLAUDE.md` (full, from disk); `sim/fit.py` and `sim/simulator.py` (before editing); `tmp/check_sim.py` (first 31 lines, before editing). `fit()` and the check scripts also read `data/history.jsonl`.

**Rule-by-rule comparison with the current description**

- Lines 39, 54, 58, 60, 62, 66–69 (Agent 3 on the phones and the 10-minute period, timed events and order, arrival rules 1–3, end-of-service steps 1–4): unchanged. The model already implements them.
- Lines 33, 37, 40, 44, 48–50, 73–74, 76–83 (queue, start-of-day state, waiting, outputs y1–y4): unchanged.
- Line 87 (arrivals, one rate per period): unchanged.
- **Lines 88–89 (service requirements): changed.** The old model used one lognormal for all agents. It now uses one for Agents 1 and 2 pooled and a separate one for Agent 3. The remaining-service draw uses the distribution of the agent serving the call.

**What changed in the code**

- `sim/fit.py`: fits two lognormals, `agents_1_2` and `agent_3`, using maximum likelihood. Arrival rates are unchanged.
- `sim/params.json`: regenerated. `params['service']` now has the two keys above instead of a single `mu`/`sigma`.
- `sim/simulator.py`: each new service requirement and each remaining-service draw uses the distribution of the agent who starts or is serving the call. The old single `mu`/`sigma` is gone.
- `tmp/check_sim.py`: the service-fit check now tests each group against its own lognormal.

**Fitted values**

- Agents 1 and 2: mu = 0.9914, sigma = 0.4861, n = 3,374. KS p = 0.87.
- Agent 3: mu = 1.6899, sigma = 0.4796, n = 511. KS p = 0.77.

These are reported only. Both families fit the recorded service requirements well.

**Checks (debug only; no comparison with recorded outputs or events)**

- `tmp/check_timer.py`: all pass. This covers the Agent 3 lifecycle, the `today` inference, and split-run consistency.
- `tmp/check_sim.py`: its deterministic and split-run checks pass.
- Ad hoc checks with extreme custom parameters: a new Agent 3 requirement draws from `agent_3` (about 20.1 with mu = 3). A remaining-service draw for Agent 1 draws from `agents_1_2` (about 0.05 with mu = −3). A remaining-service draw for Agent 3 draws from `agent_3` (about 20.1).

READY FOR REVIEW — Agent 3 now has his own lognormal service distribution, separate from Agents 1 and 2. The fit, the params structure, the draws and the checks are all updated.