# Round 2 review

## Problems found

### 1. Technician 3 takes a larger share of repairs in the model than in the real shop (unexplained)

- **What the model does:** Technician 3 completes 3,590 of 12,518 repairs in the 10 runs, a share of 28.7%.
- **What the real system does:** Technician 3 completes 311 of 1,245 repairs (`data/events.csv`, `start` rows with `server` = 3), a share of 25.0%.
- **Evidence:** the gap is 3.7 percentage points. The binomial standard error of the real share is about 1.2 points, so the gap is roughly 3 standard errors. The gap is not explained by the dispatch logic, which I checked and found to match the description (see below). Arrival volume matches (83.5 per day in the model against 83.6 in the real log).
- **Likely cause, not confirmed:** the share Technician 3 takes depends on how long Technicians 1 and 2 are busy, and so on the repair-time parameters. The round-2 `params.json` is unchanged from round 1, and I could not verify it (`fit.py` reads `history.jsonl`, which is not in `data/`). I could not compare the real and model repair-time distributions by type, because that needs computing from the raw log, which I cannot run.
- **What the rule should be:** the dispatch rule is correct as stated. The collector should check the repair-time model, in particular the per-type lognormal fit, against the real `start`/`depart` durations, and the builder should refit from the real log. The fit must read the real data format (`events.csv`); the current `fit.py` cannot run on `data/`. If the refit still leaves the Technician 3 share about 3–4 points above the real one, look at the real per-day shares for an effect that the model lacks.

## What I checked

- **Round-1 defect fixed:** in `simulator.py` line 174, a finished job now leaves the shop (`shop.busy[s - 1] = None`) and is not appended to `shop.queue`. The event log confirms it: 12,375 `depart` events against 12,527 `arrive` events, one departure per job with the remaining jobs still in service at the end of their day. Round 1 had 34,337 departures against 12,558 arrivals.
- **Arrivals:** 12,527 arrivals over 150 day-runs (83.5 per day), against 1,254 over 15 days in the real log (83.6 per day). The arrival code (exponential gaps at the period rate, uniform type A/B/C) is unchanged and matches the description.
- **Dispatch, by trace:** the first 60 events of run 1, day 1 match the rules:
  - Jobs of type B go only to Technicians 2 or 3, and type A only to 1 or 3 (for example, job 2 on server 2 at 12.81; job 5 on server 3 at 25.29).
  - Type-C first: at 96.64 Technician 2 takes job 15 (type C, arrived 94.79) ahead of job 14 (type B, arrived 91.92), and at 91.85 Technician 3 takes job 12 (the oldest type C).
  - Technician 3 is used only when no specialist can take the job (for example, job 10 on server 3 at 88.06, while Technician 2 was busy and Technician 3 free).
- **Code (`simulator.py`, unchanged apart from line 174):** eligibility `CAN` (line 17), `_choose` (type-C first, then FIFO by arrival time and id, lines 67–73), dispatch order 1, 2, 3 (lines 75–88), completions before arrivals at the same instant (line 159), lognormal repair time per type with the same parameters for all technicians (lines 64–65), and no breaks in the code.
- **Outputs:** the round-2 outputs are in the real range. For example, run 1, day 1: y1 between 0 and 10.3 minutes, y2 between 0 and 0.6, and y4 between 0 and 1.9. Real day 1 has y1 between 0 and 20.8, y2 between 0 and 1.0 (period 7 has a single start, by Technician 3), and y4 between 0 and 3.7. The model no longer grows without limit through the day.
- **Not verified:** the repair-time parameters (see Problem 1), the per-period arrival rates, and the driver that links days and periods (not in `model/sim/`).

VERDICT: PROBLEMS FOUND
