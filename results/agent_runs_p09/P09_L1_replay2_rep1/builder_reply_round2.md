Rebuilt `sim/fit.py` and `sim/simulator.py` for the three changes in "Changes from the previous version". The required runs both completed.

**Files read since my last message:** `builder/CLAUDE.md` (from disk), `builder/sim/fit.py`, `builder/sim/simulator.py`, `builder/sim/` (glob listing), and the first line of `builder/data/history.jsonl` (only as the test state for the single `simulate_period` run). I also created `builder/tmp/run_once.py` for that run.

**What changed**

1. **Agent 3 idle time** (`simulator.py`):
   - A completion by Agent 3 with nobody waiting now sets an idle return at `t + 10`, instead of sending him to the back office at once.
   - An arrival that finds Agents 1 and 2 busy, with Agent 3 idle, goes to Agent 3 at wait 0, and the idle return is cancelled.
   - At 10 minutes, if he is still free, he goes to the back office. The return is not recorded as an event, since the event types are only arrive, start and depart.
   - Back office means "not busy and not idle", so step 2 (the 4-or-more rule) checks that as well.
   - At `t_start`, idle status is reconstructed from `state['today']['agents'][2]['last_completion']`: idle if he is not serving and `last_completion + 10 >= t_start`, otherwise back office. This relies on `agents` being a list indexed by agent number, as the description says.
2. **Separate service distributions** (`fit.py`, `simulator.py`):
   - Agents 1 and 2 share one lognormal; Agent 3 has his own. Both are fitted by the same maximum-likelihood formula as before.
   - `params.json` keys are now `service_log_mean_agents12`, `service_log_sd_agents12`, `service_log_mean_agent3`, `service_log_sd_agent3`, plus sample counts. The old single `service_log_mean`/`service_log_sd` keys are gone.
   - The simulator draws each new call's service, and each residual service, from the distribution of the agent serving it.
3. **Processing order**: at the same instant, completions come first, then the idle return, then arrivals.

**Runs**
- `python sim/fit.py data` saved `sim/params.json`. Fitted values: Agents 1–2 log-mean 0.9914, log-sd 0.4861 (3374 calls); Agent 3 log-mean 1.6899, log-sd 0.4796 (511 calls).
- One `simulate_period` call on the first recorded state, `record=True`, ran and returned `y`, `events` and `state` in the required format. Output: `y = (0.280, 0.0, 0.0, 0.047)`, 14 events, state keys `ids`, `queue`, `servers`. I did not compare these outputs with the recorded ones.

READY FOR REVIEW