The collector changed one rule, and the model now matches the current `CLAUDE.md`. The rebuild is ready for review.

**Files read this round:** `CLAUDE.md` (from disk, full). I also grepped `sim/simulator.py` for the threshold line, and edited `sim/simulator.py` and `tmp/debug_checks.py`.

**Comparison with the current System description:**
- Line 37 (capacity 8), line 39 (balking), line 41 (Server 1 rule), line 45 (departures), lines 47–49 (order of processing), lines 53–56 (outputs), line 60 (arrivals), line 62 (service), line 64 (remaining service), and lines 104–119 (interface): unchanged, and the code already matches them.
- **Line 43 (Server 2) changed:** the threshold went from "at least **5** customers are waiting" to "at least **3** … (the front customer is one of them)".

**What I changed:**
- `sim/simulator.py`: `OVERFLOW_THRESHOLD` = 3 (was 5). The check already counts the whole queue, including the front customer, so no other code changed.
- `tmp/debug_checks.py`: the Server 2 test now checks that 3 simultaneous arrivals do not start Server 2 and 4 do. The test had also been counting later starts, so I limited it to starts at the arrival instant.
- `sim/fit.py` and `sim/params.json`: unchanged. The threshold is not an input-model parameter, so the fitted values stand.

All debug checks pass with the new threshold, including the invariant checks on Server 2 starts (each must have at least 3 waiting).

READY FOR REVIEW — rebuilt for the threshold change to 3 (Server 2 rule, line 43). Other rules and input models unchanged.