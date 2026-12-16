I re-read `CLAUDE.md` from disk and found one difference. I updated the model to match and re-ran the logic checks.

**Files read in this message:** `builder/CLAUDE.md`. I also edited `sim/simulator.py` and appended tests to `tmp/test_logic.py`, and ran that test script. I did not read `data/`, and `sim/fit.py` and `sim/params.json` are unchanged.

**Comparison with the System description**
- Line 48 changed. It is now: "let n be the number of Standard customers waiting at time t (including the oldest one) and w the time the oldest waiting Standard customer has waited… If w + n/2 is at least 5… take the oldest waiting Standard customer." Previously the rule was "the oldest waiting Standard customer has waited at least 5 minutes". **This was the only change, and I implemented it.**
- Lines 47, 49–50 (rules 2 and 3), 52 (selection only at agent-free instants), 54 (event order), 56 (day structure), 62 (starts counted in window), and 66–79 (input models) match the model unchanged. I checked them against the current file and nothing else differs.
- Fit: unchanged. The model still fits μ and the 32 rates from `history.jsonl`, and `sim/params.json` is the same.

**What changed in `sim/simulator.py`**
- In the departure handler, Standard priority now checks `(t − arrival of oldest Standard) + (number of Standard waiting)/2 ≥ 5`, instead of the oldest Standard's wait alone being ≥ 5.

**Checks**
- The existing logic tests still pass.
- New threshold tests pass: with one Standard waiting, w = 4 gives Premium and w = 4.5 gives Standard. With two Standard waiting, w = 4 gives Standard and w = 3.9 gives Premium. With five waiting, w = 2.5 gives Standard. With no Premium waiting, Standard is taken.

READY FOR REVIEW — rebuilt `sim/simulator.py` for the new selection rule 1. Fit and parameters are unchanged.