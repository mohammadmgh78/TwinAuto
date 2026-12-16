# Round 2 review

## Problems found

### 1. In the 2–5 minute band the model always serves the waiting Standard customer first; the real system does not

- **What the model does:** the Standard-first switch is at 2 minutes (the round-1 report's fix). When the longest-waiting Standard customer has waited 2 minutes or more, that customer is always served first. In 10 runs the model's decisions with both types waiting and a Standard head waiting 2 to 5 minutes (4,815 decisions) serve Standard 100% of the time.
- **What the real system does:** in the same situation (454 real decisions) the Standard head is served in 356 cases (78%) and the Premium customer in 98 (22%). The real switch is at 2.00 minutes; below 2 minutes Standard is never served first (0 of 590 decisions), and the model matches that boundary exactly. The mismatch is only in the band above it. The round-1 report flagged this as unexplained; the round-2 model does not reproduce it either.
- **Consequence in the outputs:** the model's Premium customers wait longer and hang up more often than the real ones.
  - Mean Premium wait (customers who start service): real 1.02 min, round 2 model 1.15 min. The difference is about 0.13 min; the standard error of the real mean is about 0.04, so this is about 3 standard errors.
  - Premium hang-up share: real 2.3% (46 of 2,030), round 2 model 3.3%. Binomial z about -2.6.
  - Per period, round 2 is close at the peak (period 4 y1: real 1.85, model 1.88; period 11 y1: real 2.15, model 2.13) but is too high in periods 2, 3 and 10 (period 10 y1: real 0.96, model 1.34).
- **Evidence this band is what matters:** in a reviewer-side simulation with the round-2 inputs, the 2–5 minute band with Premium first in a fraction of decisions moves Premium wait and hang-up in the direction of the real data. Serving Standard 100% of the time gives Premium wait 1.13 and hang-up 3.0%; serving Standard 78% of the time gives 0.94 and 1.9%. The real values (1.02 and 2.3%) lie between these, so a share of about 90% is the likely fit. This is an indication from my own simulation, not a measured rule.
- **Rule it should be:** keep the 2-minute threshold. In the band from 2 to 5 minutes the Standard head is served first only most of the time, with Premium first in roughly 10–22% of cases. The collector should check whether the real choice depends on something not yet identified; I could not find a driver in round 1 (Premium wait, wait difference, queue lengths, agent, time, previous decision). Until a cause is found, the rule should be stated as a share, not as a deterministic cut-off.

## What I checked

- **Queue rule (2-minute switch):** 0 violations in all 10 runs. Runs 1–5: 12,764 decisions; runs 6–10: 12,859 decisions. With the 5-minute rule of `user_prompt.md` the same runs show 2,362 violations in runs 1–5 alone, so the model is using the 2-minute rule.
- **Lowest-numbered free agent:** 0 violations in 49,169 starts across 10 runs.
- **Patience (Weibull, censored maximum likelihood, hang-ups as events):** round 2 gives Premium shape 2.40, scale 11.5 min (681 hang-ups); Standard shape 2.46, scale 4.6 min (3,303 hang-ups). Real: Premium 2.45 (CI 2.05–2.85), 11.6 (10.1–13.7); Standard 2.47 (2.29–2.66), 4.5 (4.3–4.8). Round-1 problem 2 is fixed: the two types now have separate distributions and both fall inside the real intervals.
- **Service times (lognormal, censored fit):** round 2 mu 0.982 (Premium) and 0.983 (Standard), sigma 0.48 for both. Real: mu 0.971 and 0.986, sigma 0.48. Match.
- **Arrivals:** Poisson with a separate rate per type and period. Round 2 averages 354.4 calls per run-day (real 350.6). Per-period counts agree with the real means within sampling noise (largest gap 0.54 calls for Premium and 0.78 for Standard, averaged over 15 days).
- **No hang-up after service:** no customer in round 2 both hangs up and starts service. 192 customers are still in service at day end, which is expected for a 480-minute cut-off.
- **Standard hang-up share:** round 2 10.1%, real 10.9% (within noise; z about 1.4).
- **Output definitions:** round 2 `outputs.csv` (2,400 rows) matches my recomputation from its event log to within 1e-6.
- **Not checked:** the model's code and parameters (not available to me). The description in `documents/user_prompt.md` still says a 5-minute threshold and one Weibull for both types. The round-2 model follows the corrected rules instead, so the collector's description file is out of date with the model. This is not a model problem, but the collector should update the description.

VERDICT: PROBLEMS FOUND
