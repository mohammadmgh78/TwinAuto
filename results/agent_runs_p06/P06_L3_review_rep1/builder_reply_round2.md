I re-read CLAUDE.md from disk and compared it with the model. Three parts of the System description changed, and I've updated the model to match.

**Files read since my last message:** `CLAUDE.md` (from disk). The fit and check scripts read `data/history.jsonl`. I did not open `data/events.csv`.

**What changed, and what I did**

1. **Agent-free rule (lines 47–56).** The old rules (Standard waiting ≥5 → take it; else latest Premium; else earliest Standard) are replaced by:
   - no Standard waiting → take P* (earliest Premium);
   - no Premium waiting → take S*;
   - both waiting: w ≥ 5 → take S*; otherwise take S* with probability q(w) and P* with probability 1−q(w), using `rng`.
   
   `q` is the step function on lines 54: 0 below 2.5, then 0.05, 0.175, 0.55, 0.85, 1.0 from 4.5. In `sim/simulator.py` the rule is in `select_from_queue`, and `_q` holds the steps. Note that P* is now the earliest Premium, not the latest.

2. **Service requirements (line 72).** Now lognormal, not exponential. `sim/fit.py` returns `service_mu_log` and `service_sigma_log` (MLE: mean and population SD of the logs). Each new service start draws `rng.lognormal`.

3. **Remaining service (line 74).** Now the lognormal conditioned on T > e. The simulator draws u between F(e) and 1, computed in the upper tail for accuracy, and sets T = F⁻¹(u). The remaining service is T − e. This replaces the exponential draw.

**Unchanged lines I compared:** the Logic and Input-model text on lines 39–45 (arrival rule), 58 and 62 (ties and same-instant order), 66 (outputs), 70 (Poisson arrival rates), and 116–127 (interface). The simulator's code for these was already correct, so I left it alone.

**Files written:** `sim/fit.py`, `sim/simulator.py`, `sim/params.json` (regenerated), and the tmp scripts `tmp/smoke_rules.py`, `tmp/smoke_rule3.py`, and `tmp/check_inputs.py`.

**Debug checks on made-up states** (not validation):
- The earlier scenario now gives the rule-2 result: at t=10 agent 1 takes the Standard that waited 9 minutes, and agents 2 and 3 take the earliest Premium calls (y=(6.0, 2.25)).
- q(w) matches the step values at every boundary tested.
- With w=2.0, 50 of 50 starts are Premium; with w=4.7, 50 of 50 are Standard.
- Remaining service is always positive, and the total always exceeds the elapsed time. The mean remaining service at e=0 is 2.98, close to the lognormal mean of 3.00.

**Input-family checks** (recorded inputs only; families unchanged as instructed):
- Service times vs the fitted lognormal: KS D=0.007, p=0.97. This family fits well.
- Arrival gaps vs the exponential, rescaled by rate: Premium D=0.056, p≈0; Standard D=0.034, p=0.004. Weak but significant departures.
- Per-period count variance/mean ranges 0.44–1.58, consistent with Poisson noise.

**Interpretation choices**, as before: ids for a mix of fixed and simulated arrivals are numbered together from `t_start`; a zero-service start at the same instant as a finish is processed in the same finish loop; for in-service customers with `total` None, the reported `total` is the finish time minus the start time.

READY FOR REVIEW. Summary: the simulator now uses the updated agent-free rule (with `rng`-drawn q(w)), lognormal service fitted by MLE, and conditional-lognormal remaining service. The fitting and smoke scripts are updated to match.