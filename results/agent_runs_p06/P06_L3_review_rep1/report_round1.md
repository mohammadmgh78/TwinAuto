## Problems found

### 1. Premium customers are taken in first-come order, not most recent first (Rule 2)

- **Simulator:** when an agent frees and no Standard qualifies under Rule 1, it takes the Premium customer with the latest arrival time (`submission/round1/sim/simulator.py`, `select_from_queue`, the `latest_p` loop, lines ~169–174). The description says the same.
- **Real system:** it takes the Premium customer who arrived **earliest** among those waiting.
- **Evidence:** in `data/events.csv`, every agent-freed decision where at least two Premium customers were waiting (385 decisions) started the earliest-arrived waiting Premium. None started the latest. Example: day 1, period 3, t = 5.903. Premium 5 starts on agent 1 while Premium 6 (arrived 5.066, the latest-arrived Premium waiting) is still in the queue. Under the description's rule the agent would have taken 6.
- **Effect:** replaying the 240 recorded periods with the recorded inputs, the simulator's start sequence matches the real log in 143 periods. With only this rule changed to earliest-first it matches in 175.
- **Rule should be:** when the Standard rule does not apply, the agent takes the **earliest-arrived waiting Premium** (first come, first served within Premium).

### 2. Standard customers are taken before 5 minutes of waiting, while Premium customers wait

- **Simulator:** the Standard customer who has waited longest is taken only if it has waited at least 5 minutes at the moment an agent frees. Otherwise a waiting Premium is taken.
- **Real system:** in 257 of the 913 agent-freed decisions where a Premium was waiting and the oldest waiting Standard had waited less than 5 minutes, the agent took the Standard. Examples:
  - Day 1, period 4, t = 6.885, agent 1. Standard 5 (arrived 4.247, waited 2.64 min) starts. Premium 12 (arrived 6.312, waited 0.57 min) is waiting and starts at 7.336 on agent 3.
  - Day 1, period 4, t = 20.724, agent 2. Standard 22 (arrived 15.984, waited 4.74 min) starts. Premium 14 (arrived 8.574, waited 12.15 min) is waiting and starts at 22.451.
- **What is confirmed:** the 5-minute trigger is sufficient. Whenever the oldest waiting Standard had waited 5 minutes or more at an agent-freed moment, the agent took a Standard (178 of 178). A Premium was never taken in that case.
- **What is not:** the trigger is not a fixed 5 minutes. Among the decisions where a Standard has waited under 5 minutes and a Premium is waiting, the share taken as Standard rises steeply with the Standard's wait. Roughly: about 0–10% for waits of 2.5–3 min, 10–25% for 3–3.5, about 55% for 3.5–4, about 85% for 4–4.5, and 100% for 4.5–5.
- **Hypotheses I tested and rejected** (all against the 1,091 decisions with both a Standard and a Premium waiting, and all in `tmp/`):
  - Any fixed threshold from 0 to 10 minutes on the oldest Standard's wait. The best is 3.5 min, with 84 wrong decisions. 5 min gives 257 wrong.
  - First-come-first-served between the oldest Standard and the oldest Premium (551 wrong).
  - Comparing waiting counts (Standard count ≥ Premium count: 599 wrong).
  - Dependence on the freeing agent, the period, the day, the type of the customer that just finished, or how many times the Standard was already passed over.
  - A logistic fit on the waits and counts gave only degenerate (perfectly separating, unstable) fits, so it identifies nothing.
- **Replay:** with a 3.5-min threshold (plus the earliest-Premium fix), 190 of 240 periods match the real start sequence, and 380 of 480 recorded outputs match. That is better than 5 min but still wrong in 50 periods, so 3.5 is not the rule.
- **Rule should be:** not determined. The description's Rule 1 (fixed 5-minute trigger, checked at agent-freed moments) does not reproduce the real choices. I could not identify the rule that does. The collector should not copy 3.5 minutes into the description as fact without a further analysis of the data.

### 3. Service requirements are not exponential

- **Simulator:** service requirements are exponential with one rate, μ = 0.33318 per minute (`params.json`, `service_rate`; fitted by `fit.py`).
- **Real system:** the 4,574 recorded service requirements in `history.jsonl` have mean 3.00 min, SD 1.50 min, and coefficient of variation 0.50. An exponential has CV 1.0.
  - Quantiles: 5% at 1.26 min, median 2.68, 95% at 5.82.
  - Share above twice the mean: 4.3% in the data, 13.5% under an exponential.
  - KS test against an exponential with the same mean: p < 1e-10.
  - A gamma fit (shape 4.7, scale 0.64 min) is much closer but is still rejected (KS p ≈ 4e-6).
- **Same distribution across types and agents:** completed-service means are 2.90 min for Premium and 2.92 for Standard, and 2.91, 2.95 and 2.88 for agents 1, 2 and 3. So one common distribution is supported.
- **Rule should be:** one service-time distribution for all customers and agents, with mean ≈ 3.0 min and CV ≈ 0.5. A gamma with shape ≈ 4.7 and scale ≈ 0.64 min is a reasonable start. The empirical distribution of the 4,574 values is the safest option. The collector should choose; the current exponential is rejected.

## What I checked

- **Arrival-driven starts:** when a customer arrives to an idle system, the real log always starts it on the lowest-numbered idle agent (2,338 of 2,338).
- **Standard choices in general:** every Standard that started from the queue was the earliest-arrived waiting Standard, both in the 5-minute cases and in the cases in Problem 2.
- **Arrival process:** the per-period arrival counts have dispersion (variance / mean) near 1 for both types, consistent with Poisson. Arrival offsets within a period are uniform (KS p = 0.68 Premium, 0.69 Standard). The counts total 4,575 arrivals in both the history and the log.
- **Fitting arithmetic:** the rates are counts / (15 days × 30 min), as the description says. μ = (number of service requirements) / (their sum) with 4,574 requirements. Both match the code.
- **Service order:** the recorded service list is in start order. Aligned by start, it matches the real depart − start durations for all 4,121 services that finish in the period (0 mismatches).
- **Round-1 model log:** re-running the submitted code on every recorded period reproduces `model_log/round1.csv` exactly (240 of 240 periods).
- **Replay outputs:** with the recorded inputs, the submitted simulator matches 345 of 480 recorded y1/y2 values and 143 of 240 periods' start sequences. The mismatches come from Problems 1 and 2.
- **Remaining-service path:** not exercised. All 240 recorded states give the full service total, so no remaining-service draws occur in the history. I did not validate that path.
- **Not tested:** the order of simultaneous events (finishes before arrivals at the same instant). Real timestamps are continuous and I found no ties to test against.

Scratch scripts are in `tmp/`. No files outside `tmp/` and `reports/` were changed.

VERDICT: PROBLEMS FOUND
