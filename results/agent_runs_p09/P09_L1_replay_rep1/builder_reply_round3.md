I re-read CLAUDE.md from disk and compared it with the model. The only difference from the last round is the service-requirement input model. The logic is unchanged.

## What changed in the description

- **Line 94 (service requirements):** it was one lognormal for all agents, with a single μ and σ. It is now a common σ, a mean of μ_12 for Agents 1 and 2 together, and a separate μ_3 for Agent 3. Each draw uses the mean of the agent that starts the call. The parameters are the same in all periods.
- **Line 95 (calls already in service):** the total is drawn from the lognormal of the agent serving the call, using that agent's μ and the common σ.

I compared the logic lines 33–89 and the arrival line 93 with the previous version and found no differences. The clauses about Agent 3 and the time-out (lines 61, 63, 65–70) are unchanged.

## What I changed

- **`sim/fit.py`:** σ is the pooled within-group standard deviation of log service times, μ_12 is the mean of log service times for Agents 1 and 2, and μ_3 is the mean for Agent 3. The fit uses only the `service` fields of `history.jsonl`.
- **`sim/simulator.py`:** the agent's mean is used for new draws and for the in-service draw. The rest of the logic is unchanged.
- **`sim/params.json`** was rewritten: σ = 0.4852, μ_12 = 0.9914, μ_3 = 1.6899. The counts are 3,374 service times for Agents 1–2 and 511 for Agent 3. The arrival rates are unchanged.

## Checks

I only checked inputs and debugging, not outputs. Service times against the fitted lognormal (KS): Agents 1–2, D = 0.010, p = 0.85; Agent 3, D = 0.031, p = 0.68. Both fit well, so I kept the named family. The debug suite in `tmp/debug_sim.py` passes: the rule replay (including time-out) on 300 random periods, the directed time-out cases, the state-based time-out, split windows, and 100 made-up states.

Files read since my previous message: `CLAUDE.md` (from disk). The fit and check scripts loaded `data/history.jsonl`. I did not open `data/events.csv` this round.

READY FOR REVIEW. Summary: Agent-specific service means (μ_12 for Agents 1–2, μ_3 for Agent 3) with a shared σ are now in `fit.py`, `simulator.py` and `params.json`. The logic is unchanged.