Changes this round: one System description line changed, and the model now matches it.

**What changed in CLAUDE.md**
- Line 45, Server 2 rule: the threshold changed from "at least 5 customers are waiting" to "at least **3**". I changed `_S2_THRESHOLD` in `sim/simulator.py` from 5 to 3.
- Every other line I compared is unchanged: capacity 8 (line 37), Server 1 rule and Server 2 check moments (44–46), processing order (48), simulation window (50), outputs (62–64), recorded state (66), and input models 1–3 (72–76).

**Test updates in `tmp/test_sim.py`**
- The hand-traced scenario depended on the threshold, so I re-traced it by hand for threshold 3. The new expectations are: starts, departures, no balks, y1 = 101/9, y2 = 20/30, and final state with customer 9 in Server 1 and an empty queue. The simulator matches them.
- Added a balk scenario (customers 8 and 9 balk at t=9 and t=10 with 8 in the system). It passes.
- Updated the split-consistency test to the new start count, and all tests pass.

**Not changed**
- `sim/fit.py` and `sim/params.json` do not depend on the threshold, so the fitted parameters are unchanged.

**Files read in this message:** `CLAUDE.md`. The simulator and test files were edited from my earlier context, not re-read this turn.

READY FOR REVIEW