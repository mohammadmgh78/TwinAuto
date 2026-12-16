The collector changed two rules, and I've updated the model to match. The rest of the description is unchanged.

**Files read since my last message:** `builder/CLAUDE.md` (re-read from disk). The debug and input-check scripts (`tmp/test_sim.py`, `tmp/check_inputs.py`) ran against `data/history.jsonl` through `sim/fit.py`. I did not open `data/events.csv`.

**What changed (CLAUDE.md vs. the previous build)**
- Line 38 and lines 49–50: capacity is now **8** (was 6). Code: `CAPACITY = 8`.
- Line 56: Server 2 starts when at least **3** customers are waiting (was 5). Code: `S2_MIN_WAITING = 3`. The wording "counting a customer who has just joined the queue" matches the existing code, since start rules run after a customer joins the queue.

Every other line I compared was unchanged and still matches the code: lines 37, 55, 57–62 (start-rule timing and S1-before-S2 order), 64–71 (event order), 73–83 (service and initial-state handling), 85–94 (outputs and recording), 96–106 (Poisson arrivals, exponential service), and 126–162 (interface).

**Other effects**
- `fit.py` and `sim/params.json` do not depend on capacity or the Server 2 threshold, so the parameters are unchanged (μ = 0.6343; λ_0 … λ_15 as before).
- The debug test for the balk and Server 2 scenario was rewritten for the new numbers. With 9 arrivals, the 9th (t = 0.9) balks, and Server 2 starts customer 1 at t = 0.4. The random-run invariant now checks at most 8 in the system.
- Input check: service times still fit the exponential poorly (KS p ≈ 0.0000). I kept the family as specified.

All debug tests pass.

READY FOR REVIEW