Rebuilt for the one change listed under "Changes from the previous version": service requirements now use two lognormal distributions, one for Agent 3 and one shared by Agents 1 and 2. Arrivals and the rest of the logic are unchanged.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`, `sim/params.json`. I also listed `sim/**` with Glob.

**What changed**

- `sim/fit.py`: service requirements are split into two groups. Agent 3 (`'3'`) is fitted alone; Agents 1 and 2 are pooled. Each group gets its own mean and standard deviation of the log (ddof=0). The old `service_mu` and `service_sigma` keys are replaced by `service_mu_12`, `service_sigma_12`, `service_mu_3` and `service_sigma_3`. The arrival-rate fit is untouched. The module docstring is updated to match.
- `sim/simulator.py`:
  - `_Run` takes a per-server `svc_params` dict (`{1: (mu, sigma), 2: ..., 3: ...}`) instead of one shared `mu, sigma`.
  - The draw for a fresh service requirement, and the conditional draw for a caller already in service at `t_start`, both use the parameters of the server's group.
  - `simulate_period` builds `svc_params` from the new keys. Nothing else in the logic was touched.

**Runs**

- `python sim/fit.py data` ran and wrote `sim/params.json`. Fitted values: arrival rate 0.5479 per minute (unchanged); Agents 1–2: mu 0.9725, sigma 0.4779 (n = 3448); Agent 3: mu 1.6520, sigma 0.4688 (n = 496).
- One `simulate_period` call with `record=True` on the first recorded state in `data/history.jsonl`, with `fixed={'arrivals': None, 'service': None}` and seed 1. It returned `y`, `events` (45 events), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`), all in the required format. It was not checked against the recorded outputs.

No files were created in `tmp/`, and no other scripts were run.

READY FOR REVIEW