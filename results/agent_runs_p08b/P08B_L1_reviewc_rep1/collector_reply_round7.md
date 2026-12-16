Round 7 is prepared. Both report problems are addressed in the description, with one part of problem 2 left as is.

**Problem 1: fixed.** The reviewer is right. My wording told the builder to draw a waiting Standard caller's patience from (w₀, 5], which is wrong when w₀ is below 2. It now says uniform on [max(w₀, a), b], and w₀ ≥ b still gives T = w₀.

**Problem 2: partly addressed.**
- **Bounds estimated from data.** Instead of the fixed 2 and 5, `a` and `b` now come from a stated rule. `a` is the smallest Standard wait with a Premium caller waiting (2.01 min in the data, so 2.0 after rounding). `b` is the largest Premium-start wait with a Standard caller waiting (4.98 min, so 5.0). I also tried a maximum-likelihood fit, but it is ill-posed here: it gave a = 1.5 and b = 5.27, driven by the edge of the search range. So I did not use it.
- **Fit source kept.** I did not switch `fit.py` to read `events.csv`, because the description's fits come from `history.jsonl`, which is in the collector's `data/`. The question of which copy of `data/` the builder sees is still open, as in earlier rounds.

**Checked this round.** The report's open question (a) is settled by the data. All 561 real Standard starts with a Premium waiting went to the longest-waiting Standard caller, so the description now says rule 2 is tested for S* only.

**Still open.** The patience shape is still an assumption (uniform), and the flat per-decision Standard shares across the band are not explained. Whether the Standard tail matches now will show in the next report.

**Files and process.** The builder's description, `spec/round7.md`, `log.md` and `conversation.md` are updated. This round used one analysis script.

DESCRIPTION READY: round 7