The rebuild is done. CLAUDE.md was re-read from disk, and the model now matches the current rules.

READY FOR REVIEW

**Files read since my previous message:** `CLAUDE.md` (from disk), `sim/simulator.py`, `sim/fit.py`. The fit run read `data/history.jsonl`, and I read `sim/params.json` back. I also changed `tmp/smoke.py` through a script. I did not open `data/events.csv`.

**Differences found and updated**

1. **Rule 2, period 0–2 case** (CLAUDE.md line 59, "`p` is `p_E` if the decision is in period 0, 1 or 2 of the day"). The simulator now takes `p_E` when the `period` argument is 0, 1 or 2. Otherwise it uses `p_S` or `p_P` by previous queue customer, as before (`sim/simulator.py`, `_choose`).
2. **Input model** (CLAUDE.md lines 88–94). There are now three probabilities:
   - `p_E` is the Standard share of band decisions in periods 0–2, with no previous-customer condition.
   - `p_S` and `p_P` are the Standard shares of band decisions in periods 3–15, split by the previous queue customer.
   - `sim/fit.py` records each decision's period, so the split is exact.
3. Rules 1, 3 and 4, the patience, arrival and service models, the outputs and the interface are unchanged. I checked them against the text.

**Refit** (`sim/params.json`):
- `p_E` = 0.308, from only **13** band decisions in periods 0–2, of which 4 took a Standard. This is a very small sample, so treat it as weakly estimated.
- `p_S` = 1.0 (352 of 352), and `p_P` = 0.0 (0 of 89), the same boundary pattern as last round.

**Tests.** `tmp/smoke.py` passes. The previous-customer tests now run at period 5, so they exercise `p_S`/`p_P`. New checks run at period 0: with `p_E = 1` the Standard is taken even when the previous queue customer was Premium, and with `p_E = 0` the Premium is taken.