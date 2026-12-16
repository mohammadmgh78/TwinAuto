# Round 4 review

## Problems found

### 1. In the 2–5 minute band the Standard-first share is far too low, and its serial dependence is overstated

- **What the model does:** the Standard-first switch is at 2 minutes (correct, see below). In the 2–5 minute band the model serves the waiting Standard customer in only 42.4% of its 4,429 decisions (10 runs). The choice is strongly serially dependent: after a Standard-first decision the next band decision is Standard-first 99.0% of the time (n = 1,008), and after a Premium-first decision 25.5% (n = 3,405).
- **What the real system does:** in the same band the Standard head is served in 78.8% of the 452 real decisions. The serial dependence is real but weaker: 95.6% after a Standard-first decision (n = 181) and 67.5% after a Premium-first one (n = 271). The round-3 report recorded this dependence; round 4 keeps it but with the wrong marginal share and a much stronger pull.
- **Consequence in the outputs:**
  - Premium mean wait (customers who start service): real 1.02 min, model 0.84.
  - Premium hang-up share: real 2.3% (46 of 2,030), model 1.2%.
  - Standard hang-up share: real 10.9%, model 12.9%.
  - Premium peak, period 11 (330–360 min): real mean wait 2.10 min, model 1.36 (z about 4.6). Period 13: real 1.13, model 0.73 (z about 2.5).
  - In the same way as round 3, Premium waits in period 1 (30–60 min) are too long: real mean 0.07 min (12% of 92 starts waited), model 0.24 (27% waited); z about -5.1.
- **Rule it should be:** keep the 2-minute threshold and the serial dependence, but set the band probabilities to the real values: about 0.96 Standard-first after a Standard-first decision and about 0.68 after a Premium-first one. Those give the real overall share of about 79%. The round-4 parameters (99% and 26%) are not supported by the data. The mechanism is still unidentified (see round 3).
- **Patience:** the round-4 Premium fit (shape 2.24, scale 13.2 min, 241 hang-ups) and Standard fit (shape 2.48, scale 4.5 min, 4,197 hang-ups) both lie inside the real bootstrap intervals (Premium shape 2.05–2.85 and scale 10.1–13.7; Standard shape 2.29–2.66 and scale 4.3–4.8). So I attribute the hang-up mismatch to the band rule above, not to patience. That attribution is an inference: I did not rerun the model with patience held fixed.

## What I checked

- **Queue rule, 2-minute switch:** the model never serves Standard first below 2 minutes and always serves Standard first at 5 minutes or more (215 decisions, all Standard). The 2-minute threshold is the one the real data show.
- **Lowest-numbered free agent:** 0 violations in 48,879 starts across 10 runs.
- **Service times (lognormal, censored fit):** round 4 mu 0.978 (Premium) and 0.986 (Standard), sigma 0.48 for both. Real: mu 0.971 and 0.986, sigma 0.48. Match.
- **Arrivals:** Poisson per type and period. Round 4 averages 355.5 calls per run-day (real 350.6). Per-period counts agree within sampling noise (largest gap 0.56 calls for Premium, 0.64 for Standard, averaged over days).
- **No hang-up after service:** no customer in round 4 both hangs up and starts service.
- **Output definitions:** round 4 `outputs.csv` (2,400 rows) matches my recomputation from its event log to within 1e-6.
- **Standard waits:** overall 0.83 min against real 0.86, which is close, though Standard hang-up share is too high (see Problem 1).
- **Not checked:** the model's code and parameters (not available to me). `documents/user_prompt.md` still states a 5-minute threshold and one Weibull for both types, and the description has not changed since round 1. The round-4 model follows the corrected rules, so the description is out of date with the model. This is not a model problem, but the collector should update it.

VERDICT: PROBLEMS FOUND
