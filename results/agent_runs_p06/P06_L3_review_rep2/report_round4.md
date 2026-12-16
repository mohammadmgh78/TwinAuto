# Validation report, round 4

Checked: `description/round4.md`, `submission/round4/sim/` (simulator.py, fit.py, params.json), `model_log/round4.csv`, against `data/events.csv` and `data/history.jsonl` (days 1–15). Scratch scripts are in `tmp/`.

## Problems found

None.

## What I checked

- **Completion rule (the round-3 problem):** the description and code now take S* when `w + 0.5 × nS ≥ 5`, where w is S*'s wait at the completion instant and nS counts the waiting Standard customers including S*, before the chosen customer is removed. Otherwise the earliest-arrived Premium is taken. No random draw is made. Case A (no Premium waiting: take S*) and Case B (no Standard waiting: take the earliest Premium) are as before.
  - Against the real log, the rule matches all 1091 Case C decisions (487 of 487 on days 1–7 and 604 of 604 on days 8–15). Earlier rounds found no rule of the form `w + c·nS ≥ T` other than c = 0.5, T = 5 on the grid I searched.
  - Round-4 simulator on the recorded inputs: the event log matches `events.csv` in all 240 periods (13,706 rows, zero mismatches), and `y1`/`y2` match `history.jsonl` in all 240 periods.
- **Input models:** unchanged from round 3, and still correct.
  - Arrivals: per-period rates by MLE; the per-period totals match the history exactly (122.5 Premium and 182.5 Standard per day), with no within-period trend.
  - Service: `fit.py` gives m = 0.98872 and s = 0.46956 (divisor n), matching my maximum-likelihood fit of the 4574 recorded requirements. The lognormal draws are correct and the in-service conditional draw is unchanged.
- **Event mechanics:** completions before arrivals at the same instant, lowest-numbered free agent for arrivals, no double-booked agent in the free-run check (480 periods).
- **Window splitting:** with one generator shared across the two windows, running each period as `[0, 15)` then `[15, 30)` from the returned state reproduces the full run in all 240 periods.
- **Free-run forecast (simulated arrivals and service, from each recorded state):** 200 runs per period. Predicted per-period means track the real per-period outputs (correlation 0.88 for Premium y1 and 0.74 for Standard y2; period-profile means over days agree within about 0.5 minutes in most periods). No individual period differs from its real per-day values at the 5% level (one-sample t-tests on each of the 16 periods). Single-period cell errors are large (mean absolute error 0.69 and 0.61 minutes), which I attribute to day-to-day sampling variation of a 30-minute period rather than to a model error, since the free-run profile does not differ systematically.

VERDICT: NO PROBLEM FOUND
