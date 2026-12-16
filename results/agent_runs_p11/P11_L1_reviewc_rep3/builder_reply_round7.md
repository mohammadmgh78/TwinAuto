Files read since my last message: `builder/CLAUDE.md`, `builder/sim/fit.py`, `builder/sim/simulator.py`, and the first line of `builder/data/history.jsonl` (for the check call only).

**Rebuild result: no code changes.** The `### Changes from the previous version` subsection lists two items:

1. **Input model 1, day factor.** The description now says `A` is the number of entries in `today['arrivals']`, including arrivals from earlier periods of the same day, and that `today` is empty at the start of each day. `simulator.py` already computes `A = len(self.today['arrivals'])` (or 0 if `today` is None) in `_day_factor`, and `m = (A + 20) / (E + 20)` with the `E + 20 == 0` guard. That matches the new wording, so I left it alone.
2. **Period boundaries.** `today` is extended by each simulated period, and the simulator does not return `today`. The extension belongs to whatever calls `simulate_period` period by period, and `simulate_period` already treats `today` as read-only. Nothing in `sim/` needs to change.

Per the rules, I then ran the two required checks on the unchanged code:

- `sim/fit.py` on `data/` saved `sim/params.json`. It was regenerated, with the same fitting logic as before.
- One `simulate_period` call on the first recorded state in `data/history.jsonl`, with `record=True`. It returned `y`, `events`, `state` and `inputs` in the required format. The script is at `tmp/one_call.py`. The call produced `y = (0, 0, 0, 0)` and 10 events. Those values are not validated here, as the rules require.

READY FOR REVIEW. Summary: rebuild, no changes to `sim/fit.py` or `sim/simulator.py`. The day-factor `A` and the period-boundary behaviour already matched the updated description. `sim/params.json` was regenerated and the single record-mode call ran cleanly.