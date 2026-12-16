Rebuilt for the updated System description. Two rules changed, and I made both edits in `sim/simulator.py`.

**What changed (compared line by line against the disk copy)**
- **Capacity 6 → 8.** Lines 40–41 ("between 0 and 8", "At most 8 customers") and 55–56 ("If the number in system is 8 … balks", "less than 8 … joins") now use 8. Code: `CAPACITY = 8`.
- **Server 2 threshold 5 → 3.** Line 61: "at least 3 customers are waiting in the queue". Code: `OVERFLOW_QUEUE = 3`.

Everything else matched what I implemented: processing order (line 47), start checks (lines 48, 60, 62–64), service and completion rules (lines 68–72), recording (lines 76–82), outputs (lines 86–88), and the input models (lines 92–98). The `fit.py` and `params.json` do not depend on capacity or the threshold, so I left them unchanged.

**Debugging check (made-up inputs, `tmp/debug_trace.py`)**
- Empty start, arrivals at 1–7, fixed service 10. The Server 2 start now happens at t=4, when the queue reaches 3. There are no balks, since the system holds at most 6 customers below capacity 8. Completions are at 11, 14, 21 and 24. Hand check: y1 = (10+12+18+20)/4 = 15 and y2 = 20/30 = 0.667. Both match the output.
- The mid-window case still runs correctly, with the ids and the end state as specified.

**Files read this round**
- `builder/CLAUDE.md` (re-read from disk)
- No `data/` files were read this round. I ran `tmp/debug_trace.py` and `grep` on `sim/simulator.py`.

READY FOR REVIEW