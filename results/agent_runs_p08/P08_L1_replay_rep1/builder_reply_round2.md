The rule now behaves as written in all four cases. I'll finish with the comparison and the file list.

**Files read since my previous message:** `CLAUDE.md` (re-read from disk), `sim/simulator.py` (lines 180–250, before editing). I also ran the debug scripts `tmp/debug_rule1.py`, `tmp/debug_sim.py` and `tmp/debug_split.py`.

**What changed (rule 1 only).** The System description now reads (CLAUDE.md lines 64–66):
- "1. If the Standard customer who has waited longest in the queue has waited at least 2 minutes, and at least one Standard customer hung up during the last 10 minutes (from the current time back to 10 minutes before it; a hang-up exactly 10 minutes ago does not count), the agent takes that Standard customer. Hang-ups count from the start of the current day: the hang-ups already recorded in `today` and those in the simulated run up to the current time. At the start of each day there are no hang-ups, and hang-ups of earlier days do not count."

My previous build had the 5-minute threshold and no hang-up condition. I changed:
1. The threshold from 5 min to 2 min (`_TAKE_S_AFTER_MIN = 2.0`).
2. Added the condition that a Standard hung up in the window (t − 10, t]. The hang-up log starts from `today['hangups']` and adds each simulated hang-up as it happens.
3. Updated the module docstring to match.

**Unchanged, checked line by line against the current CLAUDE.md:**
- Lines 35–37 (entities, three agents, one unlimited queue, customer attributes): implemented as before.
- Lines 41–42, 85–86 (Poisson arrivals, 16 rates per type): unchanged, `fit.py` estimates them.
- Lines 46–47, 87 (hang-up at patience, Weibull patience conditioned on waited time): unchanged.
- Lines 51–52, 88 (non-preemptive service, lognormal, conditioned on elapsed time): unchanged.
- Lines 56–58 (free agent takes the call at once, lowest number; otherwise queue in arrival order): unchanged.
- Lines 66, 68, 70 (rules 2 and 3, waited-longest definition, start at once with freed agent): unchanged.
- Line 74 (event order at equal times): unchanged.
- Lines 78–81 (y1–y4): unchanged.
- Lines 130–149 (interface): unchanged; the `today` argument is now used for rule 1 as the description requires.

**Fit:** the parameters do not depend on the changed rule, so `sim/params.json` is unchanged and `fit.py` was not modified.

**Debugging results (made-up states, not validation):**
- Standard hang-up 9 min before the freeing time: the Standard with the oldest arrival (arr 5, waited 5 min) is taken. ✔
- Standard hang-up exactly 10 min before: not counted; the Premium is taken. ✔
- No hang-ups: the Premium is taken. ✔
- Simulated hang-up inside the run at 9.5: the Standard is then taken. ✔
- The earlier split-consistency check still matches the whole run (41 events each).

One note: the earlier debug scripts exercised rule 1 without a recent hang-up, so their printed events may now differ. Those are debugging outputs only, not validation results.

READY FOR REVIEW