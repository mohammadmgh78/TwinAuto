# Review of round 2 model

Scope: `model_results/round2/` (10 runs x 15 days) against `data/` (real days 1–15), using the logic and distribution families in `documents/user_prompt.md`. The documents are unchanged since round 1, so I checked the round-2 results against the recorded data and the two round-1 findings. The round-1 problems are fixed. One smaller problem remains.

## Problems found

### 1. Real system sometimes serves Premium above the 2-minute threshold; the model never does

- **What the model does:** when an agent frees and the longest-waiting Standard customer has waited at least 2 minutes, it takes that Standard customer, every time. All 11,226 round-2 queue decisions where both types were waiting follow this rule exactly (100%).
- **What the real system does:** the 2-minute threshold holds, but not every time. Of the 460 real decisions with a Standard customer at 2.0 minutes or more (both types waiting), 98 (21%) start a Premium customer instead. Below 2.0 minutes the real rule is exact (0 of 590 decisions take Standard). I found no explanation in queue length, agent, period, or the Premium customer's wait. Within each type, service is first-come-first-served in the real data (100%).
- **Evidence (real data, day 1):** t = 118.8 min, agent 1: Standard customer 78 had waited 2.08 min; Premium customer 81 was started. t = 210.3 min, agent 2: Standard customer 152 had waited 2.57 min; Premium customer 154 was started.
- **Effect on outputs:** a scratch simulation (not part of the model) with the real arrivals, service times and per-type patience:
  - deterministic 2-minute rule: Premium wait 1.08 min, Premium hang share 3.0%, Standard hang share 9.5%;
  - 2-minute rule with Standard taken with probability 0.79 above 2 minutes: Premium wait 0.99 min, Premium hang share 2.2%, Standard hang share 10.6%;
  - real data: Premium wait 1.02 min, Premium hang share 2.3%, Standard hang share 10.9%.
  The residual version matches the real data more closely.
- **Rule:** keep the 2-minute threshold. Above it, the real system takes the Standard customer about 79% of the time and the Premium customer about 21% of the time. The mechanism is not known; the collector should describe the rule as observed and not invent a cause. Until a cause is found, a probability of about 0.79 for taking Standard above 2 minutes is the best-supported description.

## What I checked

- **Priority threshold:** round 2 uses 2 minutes exactly. Below the threshold it always takes Premium first; above it, Standard whenever the Standard customer is the longest-waiting. Both match the real data at the threshold (the residual above is the only difference). Round-1 problem 1 is fixed.
- **Patience:** round 2 fits one Weibull by pooled censored maximum likelihood (shape 1.84, scale 7.4 min), but the per-type fits are Premium shape 2.46, scale 11.2 min and Standard shape 2.49, scale 4.5 min, which match the real per-type fits (2.45/11.6 and 2.47/4.5). The hang-up hazard by elapsed wait also matches: Premium 0.1% / 1.2% / 2.0% / 3.5% at 0–1, 1–2, 2–3, 3–4 min (real 0.1% / 1.0% / 1.6% / 3.0%); Standard 1.8% / 8.8% / 13.6% / 17.8% (real 1.7% / 9.3% / 14.8% / 19.2%). Round-1 problem 2 is fixed.
- **Overall hang shares:** Premium 3.1% (629 hung, 19,958 served) vs real 2.3% (46 of 2,028); binomial p = 0.04, borderline and reported only as part of problem 1. Standard 10.0% vs real 10.9% (p = 0.09).
- **Arrivals:** per-period counts for each type match the real data (binomial test p ≥ 0.05 in every period).
- **Service times:** lognormal fits both types: Premium mu 0.978, sigma 0.481 (KS p = 0.97); Standard mu 0.977, sigma 0.481 (KS p = 0.77). Same for all agents.
- **Agent assignment:** a customer who arrives to a free system is started by the lowest-numbered free agent: 0 violations in 23,953 immediate starts, counting customers still in service at day end as busy. (A first count showed 61 violations; all were at the end of the day, where the log has no depart record for services still running.)
- **Queue order within a type:** 100% first-come-first-served.
- **Outputs:** `outputs.csv` recomputed from the events with the documented definitions matches all 2,400 rows (differences at most 1e-6, rounding).
- **Run status:** no `error.txt`; all 10 runs produced 15 days of results.

VERDICT: PROBLEMS FOUND
