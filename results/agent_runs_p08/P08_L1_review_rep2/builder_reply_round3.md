The rebuild is done. CLAUDE.md was re-read from disk, and I changed the model to match.

READY FOR REVIEW

**Files read since my previous message:** `CLAUDE.md` (from disk), `sim/fit.py`. The fit run also read `data/history.jsonl`, and I read `sim/params.json` back to check it. I did not open `data/events.csv`, and I did not compare any output with recorded `y` values or events.

**Differences found and updated**

1. **Queue rules** (CLAUDE.md lines 58–61). The description now has four rules:
   - Rule 1: the longest-waiting Standard has waited ≥ 5 min, so take that Standard.
   - Rule 2 (new): the longest-waiting Standard has waited ≥ 2 min and a Premium is queued, so take the Standard with probability `p`, using one `rng` draw each time the rule applies. Otherwise continue to rule 3.
   - Rule 3: take the earliest Premium if one is queued.
   - Rule 4: take the earliest Standard.
   The simulator now implements this in `_choose` (`sim/simulator.py`). The rule 1 threshold is back to 5 min, and the old 2-min threshold is gone.
2. **Standard-first probability `p`** (CLAUDE.md line 88), a new Bernoulli input. `sim/fit.py` now estimates it. The simulator reads it from `params['standard_first']['p']`.
3. **Patience and service.** Patience is still a per-type Weibull, and the description is unchanged on that point. Service is unchanged.

**Refit.** `p` = 0.784, from 454 decisions of which 356 took a Standard. The patience and service parameters are unchanged from the last build.

**Judgement call on `p`.** To count the decisions, you have to know the queue at each moment. I rebuilt it from `history.jsonl` only, using arrivals, starts and hang-ups, in processing order. I did not use `events.csv`. Every recorded outcome matched an arrival (0 unmatched). If you would rather `p` be estimated some other way, say so.

**Tests.** `tmp/smoke.py` passes. It includes a new test of rule 2 on a made-up case. With `p = 1` the Standard customer who has waited 3 min is taken. With `p = 0` the Premium is taken.