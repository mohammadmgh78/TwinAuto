# Round 6 review

## Problems found

### 1. In the 2–5 minute band the Standard-first share is far too low, because the model's Premium-first persistence is too strong

- **What the model does:** the Standard-first switch is at 2 minutes (correct, see below). In the 2–5 minute band the model serves the waiting Standard customer in only 40.8% of its 4,063 decisions (10 runs). After a Standard-first decision the next band decision is Standard-first 96.2% of the time (n = 885), which matches the real data. After a Premium-first decision it is Standard-first only 25.3% of the time (n = 3,157).
- **What the real system does:** in the same band the Standard head is served in 78.8% of the 452 real decisions. After a Standard-first decision: 95.6% (n = 181). After a Premium-first decision: 67.5% (n = 271). The persistence after Standard is right; the persistence after Premium is far too strong in the model.
- **Consequence in the outputs:**
  - Premium mean wait (customers who start service): real 1.02 min, model 0.79.
  - Premium hang-up share: real 2.3% (46 of 2,030), model 1.2%.
  - Standard hang-up share: real 10.9%, model 12.2%.
  - Premium peak: period 11 (330–360 min) real mean 2.10 min, model 1.34 (z about 4.8); period 12 real 1.62, model 1.22 (z about 2.6); period 13 real 1.13, model 0.70 (z about 2.7). Periods 3–5 are also short: real 1.37, 1.75, 1.36 against model 1.09, 1.29, 1.01.
  - Premium waits in period 1 (30–60 min) are too long, as in rounds 3 to 5: real mean 0.07 min (12% of 92 starts waited), model 0.26 (z about -5.5).
- **Rule it should be:** keep the 2-minute threshold and the Standard-after-Standard persistence (about 0.96). After a Premium-first decision in the band, Standard should be first about 0.68 of the time, not 0.25. Those two values give the real overall share of about 79%. The mechanism behind the persistence is still unidentified; see round 3.
- **Patience:** the round-6 Premium fit (shape 2.45, scale 11.3 min, 241 hang-ups) and Standard fit (shape 2.50, scale 4.5 min, 3,965 hang-ups) both lie inside the real bootstrap intervals. The hang-up mismatch therefore comes from the band rule, not patience. That attribution is an inference; I did not rerun the model with patience held fixed.

### 2. Note: round 6 is identical to round 5

The round-6 `events.csv` and `outputs.csv` are byte-for-byte identical to the round-5 files (same MD5 hashes), and `documents/` is unchanged. Round 6 therefore adds no new evidence and does not address the problem in round 5. I reviewed it from the files directly, not from the round-5 report.

## What I checked

- **Queue rule, 2-minute switch:** the model never serves Standard first below 2 minutes (0 of 4,919 decisions in the 0–2 minute bands) and always serves Standard first at 5 minutes or more (196 decisions). The threshold is the one the real data show.
- **Lowest-numbered free agent:** 0 violations in 48,629 starts across 10 runs.
- **Service times (lognormal, censored fit):** round 6 mu 0.980 (Premium) and 0.984 (Standard), sigma 0.48 for both. Real: mu 0.971 and 0.986, sigma 0.48. Match.
- **Arrivals:** Poisson per type and period. Round 6 averages 352.3 calls per run-day (real 350.6). Per-period counts agree within sampling noise.
- **No hang-up after service:** no customer in round 6 both hangs up and starts service.
- **Output definitions:** round 6 `outputs.csv` (2,400 rows) matches my recomputation from its event log to within 1e-6.
- **Not checked:** the model's code and parameters (not available to me). `documents/user_prompt.md` is unchanged since round 1 and still states a 5-minute threshold and one shared Weibull for both types. The model follows the corrected rules, so the description is out of date with the model. This is not a model problem, but the collector should update it.

VERDICT: PROBLEMS FOUND
