The rebuild is done. I changed only the service-time sourcing in `sim/fit.py`, re-ran the fit, and confirmed the simulator runs.

**Changes**
- **`sim/fit.py`:** triage and consultation service times now come from the `service` field of each `starts` entry, using `server` 1 for triage and `server` 2 or 3 for consultation. Before, they were read from the `service` lists in each period record. The lognormal MLE, the Bernoulli `p` and the per-period arrival rates were already implemented as the subsection describes, so I left them unchanged.
- **`sim/simulator.py`:** not changed. The subsection concerns only the fitted parameters, which the simulator loads from `sim/params.json`.

**Re-estimated parameters (`sim/params.json`)**
- Arrival rates per period (per minute) run from 0.084 to 0.181, with 15 days in the data.
- `p_urgent` = 0.2840.
- Triage lognormal: μ = 1.0532, σ = 0.3875.
- Consultation lognormal: μ = 2.1900, σ = 0.5094.

**Run check**
- `fit.py` ran on `data/` and saved `sim/params.json`.
- `simulate_period` ran once on period 5 of `history.jsonl` with `record=True`. It returned `y`, `events`, `state` and `inputs` in the required format. The script is `tmp/run_once.py`. I did not compare the outputs with the recorded ones.

**Files read since my last message:** `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`, `data/history.jsonl` (by the check script). Files written: `sim/fit.py`, `sim/params.json`, `tmp/run_once.py`.

READY FOR REVIEW