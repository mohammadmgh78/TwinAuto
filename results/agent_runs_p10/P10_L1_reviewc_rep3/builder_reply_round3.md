The rebuild is done. `sim/fit.py` and `sim/simulator.py` now have separate lognormals for type B by Technician 2 and type B by Technician 3, and `sim/params.json` is regenerated from `data/`.

**Changes from the previous version (per the System description)**

- **Repair time, type B by Technician 3 (Input model 3):**
  - `fit.py`: the service groups are now `A`, `B`, `C` and `B3`. `A` and `C` are fitted on all technicians as before. `B` is fitted on type-B repairs by server 2 only, and `B3` on type-B repairs by server 3 only. Type-B starts by server 1 cannot occur under the logic and are not used in any group.
  - `simulator.py`: a helper `_service_key(job_type, server)` returns `B3` for type B at server 3 and the job type otherwise. The lognormal draw for a new repair uses this key.
- **Remaining service time (Input model 4):** the conditional draw for a job already in service uses the lognormal for its type at the server it is in service at, so type B at server 3 uses `(mu_B3, sigma_B3)`.
- **Repair time, Logic:** covered by the same change as above.
- **Queue (Logic):** no code change. The simulator already removes a finished job from its server and never puts it back in the queue, and a job is started once, so the code already matches this line.

**Fitted parameters (`sim/params.json`)**

| Group | mu | sigma |
|---|---|---|
| A | 2.0115 | 0.4681 |
| B (Technician 2) | 2.3742 | 0.4597 |
| C | 1.6439 | 0.4800 |
| B3 (Technician 3) | 2.6765 | 0.8800 |

The arrival rates are unchanged.

**Check run**

- `fit.py` ran on `data/` and saved `sim/params.json`.
- `simulate_period` ran once on the first recorded state in `data/history.jsonl`, with `record=True`. It returned `y`, `events`, `state` and `inputs` in the required format. The script is `tmp/check_once.py`. It reads only the first line of `history.jsonl`, to get the state.

I did not compare outputs or events with the recorded ones.

**Files read since my previous message:**
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\CLAUDE.md`
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\sim\fit.py`
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\data\history.jsonl` (read by `fit.py`, and by `tmp/check_once.py` for its first line only)

READY FOR REVIEW