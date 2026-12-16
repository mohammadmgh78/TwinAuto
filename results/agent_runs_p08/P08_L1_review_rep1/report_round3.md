# Review of round 3 model

Scope: `model_results/round3/` (10 runs x 15 days, 52,719 customers) against `data/` (real days 1–15), using the logic and distribution families in `documents/user_prompt.md` and the two round-1 findings and round-2 residual. The documents are unchanged. No `error.txt`.

## Problems found

None

## What I checked

- **Priority rule:** the model takes the longest-waiting Standard customer when it has waited at least 2 minutes, and otherwise takes Premium. Below 2.0 minutes the model never takes Standard (0 of 5,839 decisions with both types waiting). The real data show the same break: 0 of 590 decisions below 2.0 minutes take Standard (round-1 analysis).
- **Residual above 2 minutes:** the real data take Premium in about 21% of decisions with a Standard customer at 2 minutes or more (98 of 460 in the round-1 analysis). The model takes Standard in 77.7%–80.8% of decisions in each bin from 2.0 to 6.0 minutes, a 79% overall rate that matches the real rate. The round-2 finding is reproduced.
- **Within-type order:** first-come-first-served for both types (100%).
- **Patience:** round-3 per-type censored Weibull fits are Premium shape 2.51, scale 11.2 min and Standard shape 2.50, scale 4.6 min. The real fits are 2.45/11.6 and 2.47/4.5. The hang-up hazard by elapsed wait matches: Premium 0.2% / 0.8% / 2.0% / 2.7% at 0–1, 1–2, 2–3, 3–4 min (real 0.1% / 1.0% / 1.6% / 3.0%); Standard 1.9% / 8.0% / 14.2% / 19.7% (real 1.7% / 9.3% / 14.8% / 19.2%).
- **Hang shares:** Premium 2.4% (496 hung, 19,829 served) vs real 2.3% (46 of 2,028); Standard 10.8% (3,492 hung, 28,898 served) vs real 10.9% (351 of 3,229). Both within sampling error.
- **Waits of served customers:** Premium 1.03 min (real 1.02); Standard 0.86 min (real 0.86).
- **Arrivals:** per-period counts for each type match the real data (binomial test p ≥ 0.05 in every period).
- **Service times:** lognormal fits both types: Premium mu 0.981, sigma 0.482 (KS p = 0.58); Standard mu 0.977, sigma 0.485 (KS p = 0.48). Same for all agents, as the documents say.
- **Agent assignment:** a customer who arrives to a free system is started by the lowest-numbered free agent: 0 violations in 24,119 immediate starts, counting customers still in service at day end as busy.
- **Outputs:** `outputs.csv` recomputed from the events with the documented definitions matches all 2,400 rows (differences at most 1e-6, rounding).
- **Not used as evidence:** the period-by-period averages of `outputs.csv` differ from the real file by up to 0.5 min in `y1`. The real file has only 15 days, so many periods contain one or two customers and the per-period means are noisy. The customer-level comparisons above are the valid ones.

VERDICT: NO PROBLEM FOUND
