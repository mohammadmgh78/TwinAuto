Files read since my last message: `builder/CLAUDE.md`, `builder/sim/fit.py`, `builder/sim/simulator.py`, `builder/sim/params.json`, and a directory listing of `builder/sim/`. The test run also read the first line of `builder/data/history.jsonl`. I have not opened `data/events.csv` directly; the fit code reads it.

**What the Changes subsection asks for, and what I did**

The subsection has three bullets. Two of them were already in the code, so I checked them against the spec and left them alone:

1. **Period factor `F` in arrivals (`simulator.py`, unchanged).** `_make_arrivals` already draws `D` from Gamma(k + N, rate k + E), then `F` from Gamma(j + N_p, rate j + D·λ·t_start), and uses `D·F·λ_period` as the rate. This matches the spec.
2. **`j` moment rule and service source (`fit.py`, unchanged).** `fit()` already estimates `j` with the moment rule, and takes service times from the `starts` entries of `history.jsonl`. This matches the spec.
3. **Arrival counts from `events.csv` (`fit.py`, changed).** This was the only real difference. I made these edits:
   - Added `import csv` and a `_read_events()` reader for `events.csv`.
   - Built a day × period count grid from the `arrive` rows, with 0 for missing cells. The day list comes from all rows in `events.csv`, so it no longer comes from `history.jsonl`.
   - Used that grid for the period rates, the daily totals (for `k`), and the `χ²` sum that gives `j`.
   - `p_urgent` and the service lists still come from `history.jsonl`, as the bullet says.

I did not restructure any other code.

**Runs**

- `python sim/fit.py` on `data/` ran and saved `sim/params.json`. Every value is identical to the previous file, including `k` = 47.27 and `j` = 7.595. That is expected, since the counts are the same in all cells.
- One `simulate_period` call on the first recorded state, with `record=True` and default window, returned `y`, `events`, `state` and `inputs` in the required format. I did not compare the outputs with the recorded ones, as the rules require.

**Choices I made**

- The day list in `fit()` now comes from `events.csv`, not from `history.jsonl`. This matches the bullet's source for the arrival counts. On this data the result is the same 15 days.

READY FOR REVIEW. Summary: `sim/fit.py` now counts arrivals from the `arrive` rows of `events.csv`, with 0 for a missing day/period cell, which is the third Changes bullet. `sim/simulator.py` is unchanged, because the period-factor change was already in place. `sim/params.json` was regenerated and is numerically unchanged.