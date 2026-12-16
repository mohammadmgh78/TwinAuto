The rebuild is done. CLAUDE.md was re-read from disk, and I made two changes to match it.

READY FOR REVIEW

**Files read since my previous message:** `CLAUDE.md` (from disk), and `sim/simulator.py` (via grep). I also wrote `sim/params.json` by re-running `sim/fit.py`. I did not open `data/events.csv`, and I did not compare outputs with the recorded history.

**Differences found and updated**

1. **Rule 1 threshold** (CLAUDE.md line 58): "whose wait is at least **2** minutes". My code had 5. Now `PREMIUM_WAIT_LIMIT = 2.0` in `sim/simulator.py:18`.
2. **Patience** (CLAUDE.md line 84): one Weibull per type, each fitted from that type's data only. Previously one shape and scale were shared.
   - `sim/fit.py`: patience is fitted separately for P and S. Output is now `params['patience'] = {'P': {...}, 'S': {...}}`.
   - `sim/simulator.py`: both the unconditional draw (at call time) and the conditional draw (for customers already waiting at `t_start`) take the customer's type.

**Unchanged.** I compared the remaining lines against my build and found no differences: arrivals (lines 39–43, 83), queue rules 2–3 and the service-start rule (line 62), patience hang-up (lines 45–48), service (lines 50–52, 85), order of processing (lines 66–70), outputs (lines 74–79), and the interface (lines 106–146).

**Refit.** The new per-type patience parameters are:
- Premium: shape 2.454, scale 11.60 (46 exact hang-ups, 1,088 censored).
- Standard: shape 2.470, scale 4.54 (351 exact hang-ups, 1,356 censored).

Arrival and service parameters are unchanged. Both optimisers converged, and all outcomes matched an arrival.

**Tests.** The smoke tests in `tmp/smoke.py` still pass. These are the hand-worked priority case, random-run invariants, and split runs. The hand case's Standard wait of 8 min clears both the old and new thresholds, so it does not isolate the threshold change. The threshold is confirmed by the grep and the code at `sim/simulator.py:18` and `:232`.