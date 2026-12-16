# Round 3 review

## Problems found

### 1. In the 2–5 minute band, Standard-first choices do not behave like independent coin flips

- **What the model does:** Standard-first switch at 2 minutes (correct, see below). In the 2–5 minute band, the model serves the waiting Standard customer in 78.2% of its 4,776 decisions (10 runs), and that share does not depend on the previous decision: 78.6% after a Standard-first decision, 77.9% after a Premium-first one (n = 1,850 and 2,903).
- **What the real system does:** the same marginal share (78.8%, 356 of 452 decisions), but the choices are serially dependent. After a Standard-first decision the next band decision is Standard-first 95.6% of the time (n = 181); after a Premium-first decision, 67.5% (n = 271). The difference is not an artefact of time of day: within the same 1-hour blocks it averages +0.27 (6 blocks with enough data), and within short gaps between decisions (under 0.5 min: 97.5% against 50%; 0.5–1 min: 100% against 73%; 1–2 min: 97% against 70%).
- **Consequence in the outputs:** the Premium peak is too short. Period 11 (330–360 min):
  - Premium mean wait: real 2.10 min (day-resampled 95% interval 1.51–2.69), round 3 1.63 (1.04–2.29).
  - Premium share who wait at all: real 85%, round 3 74%.
  - In my own simulator, adding the real serial dependence moved the period-11 Premium wait from 1.49 to 1.89 (real 2.10), which points in the right direction. My simulator is not a replica of the round-3 model, so this is an indication, not a measurement.
- **Rule it should be:** in the band from 2 to 5 minutes, the choice depends on the previous band decision: about 0.96 Standard-first after a Standard-first decision, and about 0.68 after a Premium-first one. The mechanism behind this is not known; the collector should look for a state variable (for example the last decision, or something tied to the agent or the queue) before writing a final rule.

### 2. Premium customers wait too long early in the day

- **What the model does:** in period 1 (30–60 min) the model's Premium customers wait at about the same rate as Standard customers.
- **What the real system does:** in period 1, 12% of the 92 real Premium starts waited (model 29%; z about -4.9). Customer-level mean wait: real 0.07 min, model 0.35. Day-resampled 95% intervals: real 0.02–0.13, model 0.15–0.60. These do not overlap. Period 0 shows the same direction (real 3% against model 8%, n = 70), but the sample is too small to call it.
- **Standard customers in the same periods** agree much better (period 1 share waiting: real 24%, model 24%), so this is specific to Premium early in the day.
- **Rule it should be:** I could not identify it. The Premium arrival rates, service times and patience in periods 0–1 all match the real data, so the cause is not in those inputs. The collector and builder should check what else differs for Premium customers early in the day (for example, the queue state carried over from before 30 minutes, or a time-dependent rule that the model does not have).

## What I checked

- **Queue rule, 2-minute switch:** the model never serves Standard first below 2 minutes, and never serves Premium first at 5 minutes or more (0 violations in 10,839 decisions across 10 runs). The 2-minute threshold is the one the real data show (round-1 and round-2 reports).
- **Lowest-numbered free agent:** 0 violations in 49,263 starts across 10 runs.
- **Patience (Weibull, censored maximum likelihood):** round 3 gives Premium shape 2.47, scale 11.3 min (481 hang-ups); Standard shape 2.46, scale 4.6 min (3,540 hang-ups). Real: Premium 2.45 (CI 2.05–2.85), 11.6 (10.1–13.7); Standard 2.47 (2.29–2.66), 4.5 (4.3–4.8). Both match.
- **Service times (lognormal, censored fit):** round 3 mu 0.978 (Premium) and 0.979 (Standard), sigma 0.48 for both. Real: mu 0.971 and 0.986, sigma 0.48. Match.
- **Arrivals:** Poisson per type and period. Round 3 averages 355.3 calls per run-day (real 350.6). Per-period counts agree within sampling noise (largest gap 0.46 calls for Premium, 0.68 for Standard, averaged over days).
- **Aggregate behaviour:** Premium mean wait real 1.017 min, round 3 1.014; Premium hang-up share real 2.27%, round 3 2.33%; Standard mean wait real 0.863, round 3 0.885; Standard hang-up share real 10.9%, round 3 10.8%. This is the best whole-day agreement of the three rounds.
- **No hang-up after service:** no customer in round 3 both hangs up and starts service.
- **Output definitions:** round 3 `outputs.csv` (2,400 rows) matches my recomputation from its event log to within 1e-6.
- **Per-period outputs:** of 32 period-by-type tests on customer-level mean wait, 8 exceed |z| = 2. Problem 2 concerns the early-day Premium period, which is the strongest of them (z about -7 for period 1). The others are the Premium peak (problem 1) and smaller differences that may be noise.
- **Not checked:** the model's code and parameters (not available to me). `documents/user_prompt.md` still says a 5-minute threshold and one Weibull for both types, and the decision maker's note still asks for `conversation.md` entries. The round-3 model follows the corrected rules, so the description is out of date with the model. This is not a model problem, but the collector should update it.

VERDICT: PROBLEMS FOUND
