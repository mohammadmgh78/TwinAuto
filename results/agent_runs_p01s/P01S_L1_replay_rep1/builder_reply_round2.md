I re-read CLAUDE.md from disk and compared it with the model. One rule changed, and the model now matches it.

**What changed**
- **Server 2 start threshold: 5 → 3.** Line 45 now reads "If Server 2 is idle and at least 3 customers are waiting in the queue (customers being served do not count)". `OVERFLOW_THRESHOLD` in `sim/simulator.py:12` is now 3, and the check at line 116 uses it.
- **Debug test updated.** In `tmp/debug_sim.py`, the threshold test now checks three waiting (Server 2 stays idle) and four waiting (Server 2 starts), and the other checks pass.
- **Parameters unchanged.** The threshold does not enter the fit, so `sim/params.json` is the same as before.

**Compared and unchanged** (lines quoted from the file read this session):
- Line 39 and line 55: balk when the number in the system is 8.
- Line 43: "If Server 1 is idle and at least one customer is waiting, Server 1 immediately starts the customer at the front of the queue."
- Lines 47 and 49–51: check order and same-instant processing order.
- Line 53: start checks before the first event at `t_start`.
- Line 57: customer ids.
- Line 59: starting state.
- Lines 74 and 76: arrival and service input models.
- Lines 78 and 80: remaining-service draw and fixed service values.
- Lines 119–134: the interface.

**Debug run:** `python tmp/debug_sim.py` prints "ALL DEBUG CHECKS PASSED". These are checks on made-up states only. I did not compare outputs with the history or the event log.

**Files read since my last message**
- `CLAUDE.md` (from disk)
- `sim/simulator.py` (grep of line 12 and the start-check line, plus the edit)
- `tmp/debug_sim.py` (lines 18–37)

READY FOR REVIEW — Server 2 overflow threshold changed from 5 to 3 waiting customers; all other rules and input models unchanged.