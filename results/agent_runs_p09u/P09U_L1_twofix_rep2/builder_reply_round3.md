The rebuild is done. The only change is the service-requirement split, as the "Changes from the previous version" subsection asks.

**Files read since the last message:** `C:\TwinAutoRuns\P09U_L1_twofix_rep2\builder\CLAUDE.md`, `sim\fit.py`, `sim\simulator.py`, `sim\params.json`. The directory glob on `sim/` also listed these files. `data/` was read only by `fit.py` when it ran.

**What changed**

- **`sim/fit.py`:** Replaced the single lognormal with two. Group A is the callers started on servers 1 and 2. Group B is the callers started on server 3. Each is fitted by maximum likelihood on `starts[].service`, mean and standard deviation of the log (ddof=0). The fit now returns `service_mu_A`, `service_sigma_A`, `service_mu_B`, `service_sigma_B`, plus per-group counts. The old `service_mu` and `service_sigma` keys are gone. The arrival-rate fit is unchanged.
- **`sim/simulator.py`:** Service draws now use the group of the server:
  - a new caller started on server 3 draws from group B, and on servers 1 and 2 from group A;
  - a caller already in service at `t_start` with `total` None draws its full time from its server's group, conditioned on exceeding `elapsed`.
  
  The parameters are passed in as one `svc` dict, and a small `group_params(s)` helper picks the pair. Nothing else in the logic was touched.

**Choices I made**

- The fit reads service times from `starts` for both groups, as the description specifies. The old code read the per-server `service` lists. That is a change in data source, but it is the one the group definition names.
- The `SERVERS` constant in `fit.py` is now unused. I left it in place to keep the edit minimal.

**Run results**

- `fit.py` on `data/` wrote `sim/params.json`:
  - arrival rate λ = 0.5479 calls/min;
  - group A: μ = 0.9725, σ = 0.4779 (3448 callers);
  - group B: μ = 1.6520, σ = 0.4688 (496 callers).
- One `simulate_period` call with `record=True` on the first recorded state in `data/history.jsonl` ran without error. It returned `y` = (1.033, 0.0667, 0.1333, 0.6465), 45 events, and a `state` with `next_id`, `queue` and `servers`. `inputs` had arrivals and per-server service lists of lengths 6, 8 and 1.

READY FOR REVIEW

Summary: `sim/fit.py` now fits two lognormals (group A for servers 1 and 2, group B for server 3). `sim/simulator.py` draws service from the group of the server, both for new starts and for calls in progress at `t_start`. `sim/params.json` is regenerated.