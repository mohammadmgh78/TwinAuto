# Review of round 8

## Problems found

### 1. Blocking gap, not a shown defect: the service-time parameters are not verified

- **What I could not check:** the service durations (`service` in `params.json`: mu and sigma for A, B, C and B3) cannot be checked against the real repairs by reading. Checking them needs the start and depart pairs of 1,226 completed real repairs, grouped by class, and the model's rule is only as good as those values. I did not find a defect in them, but I have not verified them, and the review step "how long repairs take" is therefore open.
- **What this round changed:** `fit.py` now reads `data/events.csv` and no longer needs `history.jsonl` for the arrivals, the type probabilities or the service times. Repairs still in progress at day end are treated as right-censored at 480 minutes minus their start. This is the fix requested in rounds 1–7. The fit can now run on the supplied data. I could not run it, so the `params.json` values are not confirmed to come from it.
- **What the counts show:** the service counts in `params.json` reconcile with the real log. `n` sums to 1,245 (A 484, B 322, C 268, B3 171), which equals the number of real `start` rows. `n_censored` sums to 19 (A 4, B 7, C 3, B3 5), which equals 1,245 − 1,226 completed repairs, where 1,226 is the number of real completions (3,725 event rows − 1,254 arrivals − 1,245 starts). So the censoring is consistent with the real day ends. This is consistency of counts, not a check of the values.
- **What would close the gap:** for each class, the mean and log-mean of the completed real repairs (depart minus start, same id and server), with the censored repairs excluded or handled in the likelihood. The estimates should be compared with the `mu` and `sigma` in `params.json`. The fit also does not check that the L-BFGS-B optimiser converged (`res.success` is not tested), so the reviewer should see the convergence status as well.

### Not a problem, but noted: the high-queue rows changed

- Round 8 has 9 output rows with y4 of 10 or more (round 7 had 3). They cluster in run 3 on day 9 (periods 12–15, y1 up to 74.3 min) and run 10 on day 15 (periods 6–13, y1 up to 70.2 min).
- Real data: 0 rows with y4 of 10 or more, and 5 rows with y1 of 30 min or more in 240 periods (2.1%). Round 8 has 28 rows with y1 of 30 min or more in 2,400 periods (1.2%). So the tail of congestion is similar in frequency. I do not treat this as a defect.

## What I checked

- **Technician shares (aggregate):** round 8 has 12,550 starts: Technician 1 5,236 (41.7%), Technician 2 4,172 (33.2%), Technician 3 3,142 (25.0%). Real: 42.8%, 32.2%, 25.0%. Match within about 1 point.
- **Type mix:** round 8 has 12,596 arrivals: A 4,758 (37.8%), B 5,163 (41.0%), C 2,675 (21.2%). Real: A 38.7%, B 40.0%, C 21.4%. Match within noise.
- **Arrival rate:** 12,596 arrivals over 150 model days (84.0 per day), against 83.6 per day in the real data. The expected count is 12,540, with a standard deviation of about 112, so the difference is within noise. The per-period rates in params.json match the real counts for the four periods I counted in round 1 (51, 103, 129 and 41).
- **Starts and departures:** 12,550 starts and 12,364 departures. The gap of 186 is about 1.2 jobs in service at each day's end. The real data gap is 19 in 15 days, about 1.3 per day. Match.
- **Round-1 re-queue bug (simulator.py:185):** still fixed.
- **Service classes (simulator.py:21-25, 72-74, 131-132; fit.py:34-38, 156-168):** the class is chosen by the server that starts the repair, in both the simulation and the fit.
- **Censoring rule (fit.py:161-168, 71-93):** the censored likelihood is written correctly. Completed repairs contribute the log-density, and censored repairs contribute the log-survival at 480 minus start. This is consistent with each day starting empty and ending at 480 minutes.
- **Dispatch (simulator.py:76-97):** unchanged and matches the spec: type C first, then the longest-waiting job; offers in the order 1, 2, 3.
- **No breaks and no queue limit:** matches the spec.
- **Output definitions (simulator.py:199-210):** unchanged and consistent with `data/outputs.csv`.
- **Not checked:** the per-class service values against the real repairs (problem 1). The harness that runs the 15 days and carries state between periods (not in `model/sim/`). The per-period y1–y4 values against the real outputs, period by period.

VERDICT: PROBLEMS FOUND
