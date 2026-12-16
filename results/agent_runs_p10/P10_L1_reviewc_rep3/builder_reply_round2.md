The rebuild is done. The only change is the queue fix in `sim/simulator.py`.

**Change made**
- `sim/simulator.py`, in the completion branch of the event loop: removed the line that appended the finished job back onto `shop.queue`. A job now leaves the shop at the end of its repair, is never re-queued, and its `depart` event is still recorded. Nothing else changed.
- `sim/fit.py`: no change. Nothing in the change concerns fitting.

**Runs**
- `python sim/fit.py data` ran once and rewrote `sim/params.json`. Arrival rates per period are in jobs per minute. Service parameters are mu/sigma of log-service-time per type (MLE, from the `starts` lists): A (2.012, 0.468), B (2.479, 0.654), C (1.644, 0.480).
- One `simulate_period` call with `record=True` on the first recorded state (period 0, `arrivals` and `service` drawn from the model, seed 1). It returned `y`, `events`, `state` and `inputs` in the required format. The run was a format check; I did not compare outputs or events with the recorded ones.

**Files read since my last message:**
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\CLAUDE.md`
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\sim\fit.py`
- `C:\TwinAutoRuns\P10_L1_reviewc_rep3\builder\data\history.jsonl` (first line only, for the format check)
- Directory listing of `sim\` (Glob)

Files written: `sim/simulator.py`, `sim/params.json`, `tmp/run_once.py` (scratch check script).

READY FOR REVIEW