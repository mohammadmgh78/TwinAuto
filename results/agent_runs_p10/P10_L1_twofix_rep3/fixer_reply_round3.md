Files read since my last message: `check/report.md`.

The step replay now has zero mismatches. Every part is at 100%: C1 1523/1523, C2 1245/1245, C3 1245/1245, timing 2518/2518, state bookkeeping 2518/2518, and no errors. I ran `check_logic.py` once (1 of 10 allowed runs).

**What was wrong:** The previous round left C1 (start or wait) unexplained. The validation report now supplies a start-or-wait surrogate in `surrogates/`, and CLAUDE.md says to apply it. The C3 mismatches came from the same steps, so they cleared with it.

**What I changed**
- **`sim/surrogates/`:** copied from `surrogates/` unchanged.
- **`sim/simulator.py`:**
  - C1 now comes from the surrogate: `start_now` decides whether a free technician starts, and `next_start` schedules checks. Checks are not recorded as events, but a start made at a check is recorded.
  - The day record is kept with `sg.Day`.
  - At one instant, completions are processed first, then arrivals, then checks.
- **`description.md`:** I rewrote the dispatch rule, added a start-or-wait paragraph, updated the same-instant order, and changed the window sentence about starting at `t_start`. Input models, headings and the "Changes from the previous version" section are untouched.
- **`log.md`:** appended a Round 2 entry with the changes and the final counts.

**Choices I made**
- **C2 (which class) keeps the description's rule** (type C first, then longest wait). The report provides no C2 surrogate, and `sg.which_class` would fall back to the alphabetically first class, which is wrong here.
- **`fit.py`, `params.json` and the input models are untouched.**
- **The earlier completion fix** (finished jobs no longer re-queue) is still in place.