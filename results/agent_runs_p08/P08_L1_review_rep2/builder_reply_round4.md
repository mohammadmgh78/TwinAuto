The rebuild is done. CLAUDE.md was re-read from disk, and the model now matches the current rules.

READY FOR REVIEW

**Files read since my previous message:** `CLAUDE.md` (from disk), `sim/simulator.py`, `sim/fit.py`. The fit run also read `data/history.jsonl`, and I read `sim/params.json` back to check it. I did not open `data/events.csv`.

**Differences found and updated**

1. **Rule 2 probability** (CLAUDE.md line 59, "`p` is `p_S` if the most recent queue customer before this decision … was Standard, and `p_P` otherwise, including when there is no earlier queue customer today"). The single `p` is replaced by `p_S` / `p_P`.
   - Simulator (`sim/simulator.py`): `prev_queue_cls` is set from the last `today['starts']` entry with wait > 0, then updated by every queue start in the simulation. With no earlier queue customer it is `None`, so `p_P` is used. One `rng` draw is made each time rule 2 applies.
2. **Input model** (CLAUDE.md line 88). Two Bernoulli probabilities are fitted (`sim/fit.py`). Each counted decision is classified by the previous queue start of that day, and `p_c` is the Standard share among decisions with previous class `c`.
3. Rules 1, 3 and 4, the patience model, the arrival model, the service model, the outputs and the interface are unchanged. I checked them against the text above.

**Refit results** (`sim/params.json`):
- `p_S` = 1.0, from 356 of 356 decisions where the previous queue customer was Standard.
- `p_P` = 0.0, from 0 of 98 decisions where the previous queue customer was Premium.

**Please note for the collector.** Both estimates sit at the edge of the Bernoulli range. In the data, the Standard customer was always taken after a Standard queue start, and never after a Premium one. The family is as specified, and I have not changed it. A deterministic "follow the previous queue customer" pattern would fit these data just as well, so the collector may want to check the family.

**Tests.** `tmp/smoke.py` passes. It includes the two rule-2 checks. With `p_S = 1` and `p_P = 0`, the choice follows the previous queue customer: with none today the Premium is taken, and with a Standard queue start earlier today the Standard is taken. The earlier checks still pass.