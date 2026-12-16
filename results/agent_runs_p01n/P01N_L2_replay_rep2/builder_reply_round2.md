The System description changed in one place, and the model now matches it. Rule S2's threshold is 3, not 5. I changed it in `sim/simulator.py` and in the debug checker.

**Rule-by-rule comparison with the new CLAUDE.md:**
- Capacity and queue (lines 38–43): unchanged. Capacity 8, FCFS queue.
- Arrivals and balking (lines 47–50): unchanged.
- Rule S1 (line 54): unchanged.
- Rule S2 (line 55): **changed**. Now "at least 3 customers are waiting" (was 5). Implemented as `S2_THRESHOLD = 3`, used in `check_s2`.
- Order of processing (lines 60–64): unchanged.
- Given state at t_start (line 70): **changed**, "at least 3 customers are waiting" (was 5). The given-state S2 check calls `check_s2`, so it uses the same constant.
- Window, fixed inputs and outputs (lines 76–86): unchanged.
- Input models (lines 90–92): unchanged. λ_p and μ are fitted as before.
- Interface (lines 112–148): unchanged.

**Changes made:**
- `sim/simulator.py`: `S2_THRESHOLD` 5 → 3.
- `tmp/debug_sim.py`: the S2 replay check now requires at least 3 waiting.

`sim/params.json` does not need refitting, since the threshold is not an input model. The debug checks pass with the new threshold (the split-window consistency test and the rule replay on 200 random periods). These are checks on made-up inputs, not validation against history.

READY FOR REVIEW — S2 threshold changed from 5 to 3 in `sim/simulator.py`, in both the Rule S2 check and the given-state check. No other differences from the description.

Files read in this message: `CLAUDE.md` (re-read from disk). Also `sim/simulator.py` (grep for the threshold) and `tmp/debug_sim.py` (debug run). No `data/` files were read this round.