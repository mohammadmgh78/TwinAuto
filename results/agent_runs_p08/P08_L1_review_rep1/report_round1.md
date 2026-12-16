# Review of round 1 model

Scope: `model_results/round1/` (10 runs x 15 days) against `data/` (real days 1–15), using the logic and distribution families in `documents/user_prompt.md`. Both problems below come from the recorded data; I did not rely on the documents for them. Under `documents/decision_maker_note.md`, the collector should record these two changes in `conversation.md` as taken under that note, with this evidence.

## Problems found

### 1. Standard-priority threshold is 2 minutes, not 5

- **What the model does:** when an agent frees and the longest-waiting Standard customer has waited at least 5 minutes, it takes that Standard customer; otherwise the longest-waiting Premium customer; if no Premium is waiting, the longest-waiting Standard. The model follows this exactly: all 24,650 queued starts in its results match a 5-minute rule (100%).
- **What the real system does:** the threshold is about 2 minutes. Among real decisions where both a Premium and a Standard customer were waiting (1,050 decisions), the longest-waiting Standard customer is taken whenever it has waited 2.0 minutes or more, and never when it has waited less. The transition is sharp: 0 of 590 decisions with a Standard wait under 2.0 min take Standard; 79% of the 460 decisions at 2.0 min or more do. A 2-minute rule matches 91% of these decisions (952/1,050); the 5-minute rule matches 66% (694/1,050).
- **Evidence (real data, day 1):**
  - t = 118.8 min, agent 1: Standard customer 78 had waited 2.08 min; Premium customer 81 was started.
  - t = 210.3 min, agent 2: Standard customer 152 had waited 2.57 min; Premium customer 154 was started.
- **Effect on outputs:** the model's waits are the reverse of the real ones. Real mean wait of served customers: Premium 1.02 min, Standard 0.86 min. Model: Premium 0.63 min, Standard 1.06 min. The model gives Premium priority too often.
- **Rule:** when an agent becomes free and the longest-waiting Standard customer has waited at least **2 minutes**, take that Standard customer. Otherwise take the longest-waiting Premium customer. If no Premium customer is waiting, take the longest-waiting Standard customer.
- **Open residual:** even above 2 minutes, about 21% of decisions with a Premium and a Standard customer waiting still start the Premium (98 of 460). I could not explain this from queue lengths, agent, period, or the Premium customer's wait. Within each type, service is strictly first-come-first-served (100% in both data sets), so the residual is not a queue-order issue. The collector should treat the 2-minute threshold as established and the residual as unexplained.

### 2. Patience is not the same for Premium and Standard customers

- **What the model does:** one Weibull for both types (fitted shape 1.94, scale 6.8 minutes). Its hang-up rate for a given time already waited is the same for both types.
- **What the real system does:** Premium customers are much more patient than Standard customers.
  - Censored maximum-likelihood fits on the real data: Premium shape 2.45, scale 11.6 min; Standard shape 2.47, scale 4.5 min.
  - Likelihood-ratio test of separate versus common Weibull: LR = 296, df = 2, p < 1e-60.
  - The hang-up rate depends only on elapsed wait, so it is independent of the queue rule. At 1–2 min waited, Premium 1.0% vs Standard 9.3% hang up; at 2–3 min, 1.6% vs 14.8%; at 3–4 min, 3.0% vs 19.2%.
  - Overall share of queued customers who hang up: Premium 46 of 2,028 (2.3%), Standard 351 of 3,229 (10.9%). Model: Premium 3.4%, Standard 10.4%.
- **Evidence the rule matters, not just the threshold:** in a scratch simulation of the real arrival rates, service times and both thresholds (not part of the model), a 2-minute threshold with a common Weibull gives a Premium hang-up share of 8.4% against 2.3% real. With the 2-minute threshold and per-type Weibulls, the simulation gives Premium 3.1%, Standard 9.7%, and waits of 1.11 min (Premium) and 0.87 min (Standard) against real 1.02 and 0.86.
- **Rule:** patience is Weibull with a separate distribution per type: Premium shape about 2.45, scale about 11.6 min; Standard shape about 2.47, scale about 4.5 min. These are rough estimates: there are only 46 Premium hang-ups.

## What I checked

- **Arrivals:** the model's arrival counts per 30-minute period, per type, match the real data. For every period the binomial test of real versus model rate gives p ≥ 0.56 (Premium) and p ≥ 0.63 (Standard). Rates are per period, as in the documents.
- **Service times:** lognormal fits both data sets well. Real: Premium mu 0.971, sigma 0.478 (KS p = 0.84); Standard mu 0.985, sigma 0.483 (KS p = 0.92). Model: mu 0.98, sigma 0.48 for both types (KS p ≥ 0.94). No significant type difference in real data (p = 0.32); no significant agent difference (ANOVA p = 0.07).
- **Agent assignment:** a customer who arrives to a free system is started by the lowest-numbered free agent. Zero violations in the real data (2,418 immediate starts) and in the model (23,911), counting customers still in service at the end of day as busy. (An initial count showed a few violations; all were at the very end of the day, where the log has no depart record for services still running.)
- **Queue order within a type:** the longest-waiting customer of the chosen type is always the one started (100% for real and model).
- **Priority rule in the model:** matches the model's own stated 5-minute rule for all 24,650 queued starts. The model's logic is internally correct; the problem is the rule itself (problem 1).
- **Hang-up behaviour:** the model's hang-up hazard by elapsed wait is consistent with its single Weibull; the mismatch is with the real data (problem 2).
- **Model outputs (`outputs.csv`):** recomputed y1–y4 from each run's events using the definitions in the documents. All 2,400 model rows match; differences are at most 1e-6 (rounding).
- **Real `outputs.csv`:** also matches the real event log in all 240 rows.
- **Run status:** no `error.txt`; all 10 runs produced results for 15 days.

VERDICT: PROBLEMS FOUND
