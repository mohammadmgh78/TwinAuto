I wrote `reports/round8.md`. The fitting code now reads the supplied data, and the aggregate checks match the real shop. I still could not verify the service durations, so the verdict is PROBLEMS FOUND, and that verdict rests on that gap, not on a defect I could show.

**What changed:** `fit.py` now takes arrivals, type probabilities and service times from `data/events.csv`. Repairs still in progress at day end are treated as right-censored at 480 minutes minus their start. This is the fix I asked for in rounds 1–7.

**The gap:** I cannot check the `mu` and `sigma` values for classes A, B, C and B3 against the real repairs by reading. That needs the start/depart pairs of 1,226 completed repairs, grouped by class. I also could not run `fit.py`, so I cannot confirm `params.json` came from it. The fit also does not test whether the optimiser converged. The report says how to close the gap.

**What checks out:**
- **Counts reconcile:** the per-class counts sum to 1,245 starts, and the censored counts sum to 19, which equals 1,245 − 1,226 completions.
- **Technician shares:** 41.7 / 33.2 / 25.0% against 42.8 / 32.2 / 25.0%.
- **Type mix:** 37.8 / 41.0 / 21.2% against 38.7 / 40.0 / 21.4%.
- **Arrival rate:** 84.0 per day against 83.6, within noise.
- **Starts and departures:** the gap is 1.2 per day, against 1.3 per day in the real data.
- **High-queue tail:** 9 rows with y4 of 10 or more, against 3 in round 7. The frequency of congestion rows is similar to the real data, so I did not report it as a defect.

**Not checked:** the per-period outputs against the real ones, and the harness that carries state between periods.

VERDICT: PROBLEMS FOUND