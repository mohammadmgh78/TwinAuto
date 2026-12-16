The System description changed in one place, and I've updated the model to match. Everything else already matched.

**Files read since my previous message:** `CLAUDE.md` (from disk, re-read at the start of this rebuild). I did not read any other file.

**What changed:** rule 1 of the selection rule now uses a threshold that depends on the number of waiting Standard customers.
- Old (my build): "If SH exists and its waiting time is at least 5 minutes, take SH."
- New (CLAUDE.md, line 47): "If SH exists and its waiting time is at least 5 − 0.5 × n_S minutes, take SH," where n_S is the number of Standard customers waiting at t, including SH (line 46).

**Model change:** in `sim/simulator.py`, `dispatch()` now computes `n_s = len(self.qS)` and takes SH when its wait is at least `SWITCH_BASE − SWITCH_PER_S × n_s` (5.0 and 0.5). Rules 2 and 3 are unchanged.

**Rest of the description checked:** I compared the Logic, Input models, Data and Interface sections (CLAUDE.md lines 35–130) against the code and found no other differences. Arrivals, lognormal service, conditional remaining service, event order, window and outputs are all unchanged. The Standard-threshold change does not affect the fitted parameters, so I did not refit. `sim/params.json` is unchanged.

**Tests (made-up inputs, debugging only):** I added two boundary tests to `tmp/smoke.py`, and all tests still pass.
- G: one Standard waiting, SH has waited 4.2 min. The threshold is 4.5, so Premium is taken: y = (2.0, NaN). Correct.
- H: two Standard waiting, SH has waited 4.2 min. The threshold is 4.0, so SH is taken: y = (NaN, 4.2). Correct.

The earlier tests A–F still behave as before. I did not validate against the history.

READY FOR REVIEW