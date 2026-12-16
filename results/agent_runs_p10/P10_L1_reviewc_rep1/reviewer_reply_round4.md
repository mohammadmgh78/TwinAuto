I wrote `reports/round4.md`. The round-4 model still does not match the real shop, and the two problems from earlier rounds are still open.

1. **Technician 3 still takes too many repairs.** The model gives 28.2% of starts (3,542 of 12,557). The real shop gives 25.0% (311 of 1,245), which is outside the real figure's likely range of about 22.6% to 27.4%. The round-4 event counts are identical to round 3, because `simulator.py` and `params.json` did not change. The gap has not been addressed. The collector should compare the real repair times by type with `params.json`.

2. **`fit.py` still cannot run on `data/`.** `fit()` calls `_read_history` unconditionally, which opens `history.jsonl`. That file is not in the data folder, so the new code for a missing `period` column and a `type` column is never reached. The `params.json` values cannot be reproduced from the data.

The simulator logic is correct: the re-queue bug from round 1 stays fixed, the dispatch order and the type-C-first rule match the description, and there are no runaway waits.

VERDICT: PROBLEMS FOUND