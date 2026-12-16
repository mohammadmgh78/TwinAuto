The model now follows the current CLAUDE.md. Three rules changed, and I updated the simulator to match.

**Differences from my previous build (quoted from the disk copy):**
- Line 39: "At most 8 customers can be in the system at any time." Was 6, now `CAPACITY = 8`.
- Line 45: "If N = 8 or more, the customer balks." Was N ≥ 6.
- Line 51: "If Server 2 is idle and at least 3 customers are waiting at that moment." Was 5, now `S2_THRESHOLD = 3`.

I also updated the module docstring, which still described the old values.

**Unchanged:** the rest of the logic and both input models. I compared lines 50, 52–53, 57–58, 62–63, 67–70, 74–80, 86–88 and 92–94 with the model, and they match. Lines 86–88 are the arrival process, and 92–94 are the exponential service model. The fit code needs no change, so `sim/params.json` is unchanged.

**Debug check (made-up inputs, `tmp/debug_run.py`):** The run with 16 fixed arrivals now shows the new rules. Balking starts at 8 in system, at arrival 8 (t=1.7). Server 2 starts at 1.2 when the queue reaches 3, and again at 6.2 and 11.2. The output is consistent with the rules, and the other debug cases are unchanged.

**Carried over from the last round:** The service-time exponential fit is poor (KS statistic 0.248 against Exp(0.634)). I kept the family as specified. The arrival fit was not tested.

READY FOR REVIEW

**Files read since my last message:** `builder/CLAUDE.md` (re-read from disk), `builder/sim/simulator.py` (to compare against the System description). I ran `tmp/debug_run.py`, which I wrote last round, and did not modify it.