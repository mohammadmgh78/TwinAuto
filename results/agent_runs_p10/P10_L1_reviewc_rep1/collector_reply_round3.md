Round 3 is prepared. The System description changed only in its input-model fit rules, and the rest of the builder's file is unchanged (verified by diff).

**What the round 2 report raised**

1. **Technician 3 share too high (28.7% in the model vs 25.0% in the data).** The report points to the repair-time inputs and says the dispatch logic is correct. I checked the real repair times per type (depart minus start, from `events.csv`). The fitted values are A (mu 2.01, sigma 0.47), B (2.47, 0.65), C (1.64, 0.48). The real Technician 3 share is A 22%, B 35%, C 12%. I did not change the dispatch logic. I cannot see the model's per-type shares, so I cannot confirm the cause. The round 3 report will show whether the gap closes.

2. **Fit not reproducible (repeated from round 1).** The report says the reviewer's `data/` has no `history.jsonl`, so the description now defines both fits from `data/events.csv` only:
   - Arrival rate per period: count `arrive` rows by their `period` column, divided by (days × 30 minutes).
   - Repair time: depart minus start for each job, both on the day clock. Jobs with no `depart` row (still in repair at day end) are not used.
   - The lognormal MLE is unchanged.
   
   The event-log fit and the history-based fit differ by at most 0.011 in mu, so the event-log rule is acceptable.

**Things for the decision maker to check**

- The reviewer's `data/` folder may differ from this one. My folder has `history.jsonl` and no `outputs.csv`.
- The Technician 3 gap may not be caused by the fit. If it persists in the next report, the dispatch or the input models need a closer look, and the decision maker should be told.

**Files**

- `spec/round3.md`: description copy, changes and open questions.
- `log.md` and `conversation.md`: round 3 entries.
- `tmp/r3_check.py`: the one check script this round.
- `tmp/sysdesc_r3.md` and `tmp/builder_CLAUDE_before_round3.md`: working copies.

DESCRIPTION READY: round 3