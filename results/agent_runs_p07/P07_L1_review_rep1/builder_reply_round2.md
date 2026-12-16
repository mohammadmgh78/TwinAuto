I re-read `CLAUDE.md` from disk and rebuilt the model. The description changed in two places, and both are now implemented and tested.

**Files read since my last message:** `CLAUDE.md` (from disk). `data/history.jsonl` was read by `sim/fit.py` and by my check script. `data/events.csv` was not read. I edited `tmp/debug_sim.py` and `sim/fit.py`, `sim/simulator.py` and `sim/params.json` were regenerated.

**What changed versus the previous build**
1. **Rule 3 (new behaviour).** I was taking the Premium customer whenever a Premium was waiting and the oldest Standard had waited under 5 minutes. The description now says: "the agent takes the oldest Standard customer with probability p(w), and the oldest Premium customer with probability 1 - p(w)". The simulator now draws `rng.random() < p(w)` in that case only.
2. **New input model, p(w).** The description adds the logistic `p(w) = 1 / (1 + exp(-(a + b w)))`, fitted by maximum likelihood to rule-3 decisions in the data. `fit()` now returns `choice = {a, b}`. Fitted values: `a = -6.406`, `b = 1.374`, converged.

**Unchanged.** Rule 1 (oldest Standard if w ≥ 5), rule 2 (oldest Standard if no Premium waiting), the processing order at the same instant, the Poisson arrival rates, the lognormal service (`mu = 0.9860`, `sigma = 0.4749`), and the truncated remaining-service draw. The arrival and service lines of `CLAUDE.md` match what I implemented.

**How the decision data was built.** `history.jsonl` records each day's arrivals, starts (with wait) and completions in `state.today`. I used the latest record of each day, which covers the day up to the start of its period. Each start was matched to its arrival by type and time (start time minus wait). For each completion with a start on the same agent at that instant, I rebuilt the queue just before that start. A decision counts when a Premium is waiting and the oldest Standard has waited under 5 minutes. That gave 906 decisions, 143 of them Standard, with no unmatched starts. Decisions in the final period of each day are not in the data, so they are excluded.

**Interpretation I chose.** If a Premium is waiting but no Standard is, the agent takes the Premium. The description does not cover this, since rule 3 needs a Standard's wait. It draws no random number in that case.

**Checks (my own, not validation):**
- `tmp/debug_sim.py` passes. It covers the rule 1/2/3 choices, with p≈0 giving Premium and p≈1 giving Standard. With p=0.5 the Standard share over 400 seeds is 0.44. Split runs reproduce the whole-period events, and the truncated-lognormal draw matches the analytic mean.
- Fit check against the decision data, Standard share by wait bin:

| w (min) | n | empirical | model mean p |
|---|---|---|---|
| 0–1 | 148 | 0.000 | 0.004 |
| 1–2 | 162 | 0.012 | 0.013 |
| 2–3 | 178 | 0.051 | 0.053 |
| 3–4 | 203 | 0.182 | 0.173 |
| 4–5 | 215 | 0.442 | 0.445 |

The logistic family tracks these rates closely.

- Earlier fit checks, unchanged: the lognormal service fit is good (KS p = 0.98). The arrival-gap check was marginal (p = 0.013), which I reported last time and have not replaced.

READY FOR REVIEW