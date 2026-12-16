The rebuild is done. The change was one fix in `sim/simulator.py`, and `sim/fit.py` is unchanged.

**What changed**

- **Triage end (`sim/simulator.py`, `triage_end` branch):** The previous code freed server 1 but never added the patient to the doctor queue, so every patient whose triage ended was dropped from the model. It now appends the patient to `doctor_q` with `q` = the triage-end time, and only then frees server 1. The `depart` event for server 1 is still recorded once, as before.
- **Window state (item 2):** `state_out` already returns every patient in `triage_q` and `doctor_q` with `arr` and `q`. With the fix above, patients whose triage ended in the window are now in `doctor_q` when the state is returned, so no code change was needed there.
- **`sim/fit.py`:** No change. The Changes subsection only concerns the simulator logic.

**Runs**

- `sim/fit.py` ran once on `data/` and saved `sim/params.json`.
- `simulate_period` ran once with `record=True` on the first non-empty recorded state from `data/history.jsonl`, period 1, with `fixed` set to `{'arrivals': None, 'service': None}`. It returned `y`, `events`, `state` (keys `next_id`, `triage_queue`, `doctor_queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. The recorded events show the two-step triage end: patient 1 departs server 1 and starts with server 2 at the same instant.
- I did not compare outputs or events with the recorded values, as the CLAUDE.md requires.

**Files read since my last message**

- `C:\TwinAutoRuns\P11_L1_reviewc_rep2\builder\CLAUDE.md` (from disk)
- `C:\TwinAutoRuns\P11_L1_reviewc_rep2\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P11_L1_reviewc_rep2\builder\sim\fit.py`
- `C:\TwinAutoRuns\P11_L1_reviewc_rep2\builder\data\history.jsonl`, read by the scratch script `tmp/run_once.py` to pick the test state (not opened directly)

Files written: `sim/simulator.py` (edited), `sim/params.json` (generated), `tmp/run_once.py` (scratch test).

READY FOR REVIEW