# Round 1 review

## Problems found

### 1. Standard customers are taken ahead of waiting Premium customers after 2 minutes, not 5

- **What the model does:** when an agent frees up and a Standard customer has waited at least 5 minutes, the longest-waiting Standard customer is served first. Otherwise the longest-waiting Premium customer is served. This is what `user_prompt.md` says. In the 10 model runs (25,216 decisions where a waiting customer starts service) the model follows this rule exactly: 0 violations.
- **What the real system does:** the switch happens at about 2 minutes.
  - Of the 1,050 real decisions where both a Premium and a Standard customer were waiting, the longest-waiting Standard customer was served in 362 cases. The smallest Standard wait at which that happened is 2.004 min. In the 590 decisions where the longest-waiting Standard customer had waited under 2 minutes, a Standard customer was never served first (0 of 590).
  - In the 454 decisions where the longest-waiting Standard customer had waited 2 to 5 minutes, that customer was served first in 356 (78%). The 5-minute rule predicts 0 of these.
  - Across all 2,442 real decisions where a waiting customer started service, the 5-minute rule disagrees with the real choice 356 times (15%). A 2-minute rule disagrees 98 times (4%).
  - Example: day 1, t = 80.87 min. Standard customer 34 had waited 3.26 min and was served; Premium customer 36 (waiting 1.07 min) was not. Day 1, t = 94.52 min: Standard customer 49 (waited 4.24 min) was served ahead of Premium customer 50 (waited 3.57 min).
- **Consequence in the output:** the model makes Premium customers wait too little and Standard customers too long. Real mean wait: Premium 1.02 min, Standard 0.86 min. Model: Premium 0.62, Standard 1.06. In the peak period 11 (330–360 min) real y1 (Premium wait) averages 2.15 min against the model's 0.92; real y2 (Standard) is 1.64 against 1.92.
- **Rule it should be:** the Standard customer who has waited longest is served first if that customer has waited **at least 2 minutes** (not 5); otherwise the longest-waiting Premium customer; otherwise the longest-waiting Standard customer.
- **Caveat (not explained):** even above 2 minutes the real choice is not deterministic. In the 2 to 5 minute band a Premium customer was still served in 98 of 454 decisions. I tested Premium wait thresholds, the wait difference between the two heads, queue lengths, agent, time of day, and the agent's previous job. None of them separates these cases cleanly. One pattern is strong: after a decision that served Standard, the next such decision serves Standard about 95% of the time, against about 68% after a Premium decision. I have not found the cause, so the collector should not write a rule for this part from my evidence alone.

### 2. Premium and Standard customers have different patience distributions

- **What the model does:** one Weibull distribution for both types. Fitted to the model's own results (censored maximum likelihood, 698 Premium and 3,344 Standard hang-ups): shape about 1.86 (Premium) and 1.90 (Standard), scale about 7.0 and 6.8 min. Both types are the same, as `user_prompt.md` says.
- **What the real system does:** the two types have clearly different patience.
  - Kaplan-Meier survival at 5 min of waiting (hang-ups are events, served customers are censored): Premium 0.88, Standard 0.28. At 2 min: Premium 0.985, Standard 0.87.
  - Censored Weibull fit to the real data (bootstrap 95% intervals): Premium shape 2.45 (2.05–2.85), scale 11.6 min (10.1–13.7); Standard shape 2.47 (2.29–2.66), scale 4.5 min (4.3–4.8). The intervals do not overlap on scale, and the Standard shape interval excludes the model's shape of about 1.9.
  - Real hang-up share: Premium 2.3% (46 of 2,030), Standard 10.9% (351 of 3,229). Model: Premium 3.4%, Standard 10.2%.
- **Rule it should be:** Premium patience ~ Weibull(shape ≈ 2.45, scale ≈ 11.6 min); Standard patience ~ Weibull(shape ≈ 2.5, scale ≈ 4.5 min). This contradicts `user_prompt.md`, which says the two types share one Weibull distribution. Per the decision maker's note, the evidence should be followed and the decision recorded in `conversation.md` by whoever writes the description. That file is outside my scope.
- **How I tested the two problems together:** I wrote a separate event simulator in `tmp/` with the real arrival rates, the lognormal service fit, and the patience fits above. First I checked that it reproduces the round-1 model: with the model's own inputs it gives Premium wait 0.60 and Standard wait 1.06 (model: 0.62 and 1.06), and hang-up shares 3.4% and 10.0% (model: 3.4% and 10.2%). Then, with the real inputs:
  - 2-minute switch, per-type patience: Premium wait 1.11 (real 1.02), Standard wait 0.87 (real 0.86), Premium hang-up 3.0% (real 2.3%), Standard hang-up 9.7% (real 10.9%).
  - 5-minute switch, per-type patience: Premium wait 0.61, Standard wait 0.77, Standard hang-up 13.2%. This does not match the real data.
  - 5-minute switch, pooled patience (the model): does not match, as above.
  So both corrections are needed. The simulator is my own construction and is not the model's code.

## What I checked

- **Arrivals:** Poisson with a separate rate per type and per 30-minute period. Real calls per day: 350.6 (Premium 135.3, Standard 215.3). Model: 355.5 (Premium 136.0, Standard 219.5). Period-by-period means match within sampling noise across all 16 periods for both types. Daily totals are not over-dispersed (Standard variance 191 against mean 215; Premium 74 against mean 135, not significant with 15 days).
- **Service times:** lognormal. Real censored fit: Premium mu 0.971, Standard mu 0.986, sigma 0.48 for both; by agent mu is 0.96 to 0.99. Model: mu 0.977 (Premium) and 0.978 (Standard), sigma 0.48. Match. Service is non-preemptive in both: no agent is assigned to a new customer while it is still serving another (checked with the agent test below).
- **Agent choice:** a customer who starts service takes the lowest-numbered free agent. 0 violations in 4,860 real starts and 49,280 model starts (all 10 runs). A customer starts at once when an agent is free and nobody is waiting: checked in the same run.
- **Queue rule other than the threshold:** when both types are waiting, the model always serves the longest-waiting Standard customer after 5 minutes, otherwise the longest-waiting Premium, otherwise the longest-waiting Standard (0 violations in 25,216 decisions). The only problem is the threshold value (Problem 1).
- **Hang-ups:** no customer in the model both hangs up and starts service; no real customer does either. Model hang-up times minus arrival times fit a Weibull distribution. Patience is not logged, so I could not check the "leave at arrival plus patience" rule directly.
- **Output definitions:** I recomputed y1 to y4 from the event logs using the definitions in `data/` and matched the real `outputs.csv` (all 15 days) and the model's `outputs.csv` (run 1) to within 1e-6. The output files are computed correctly, so the differences above come from the model's logic and inputs, not from the output calculation.
- **Not checked:** the model's code and its stated parameters (not available to me). Round-1 `error.txt` files: none present; all 10 runs produced results.

VERDICT: PROBLEMS FOUND
