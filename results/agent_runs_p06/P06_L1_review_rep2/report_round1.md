# Validation report, round 1

## Problems found

### 1. Choosing rule: the 5-minute Standard priority does not match the real system

**What the simulator does.** `simulator.py` `choose()` (lines 152–160): takes the Standard customer who has waited longest (S\*) if `t − arr(S*) ≥ 5`; otherwise the longest-waiting Premium; otherwise S\*. This is exactly rule 1 of `description/round1.md`, with a fixed 5-minute threshold.

**What the real system does.** The Standard priority threshold falls as the number of waiting Standard customers rises. The real rule is:

> When an agent becomes free, take S\* (the longest-waiting Standard customer) if `(t − arr(S*)) + 0.5 × nS ≥ 5`, where `nS` is the number of Standard customers waiting, including S\*.

Equivalently, the S\* wait needed is `5 − 0.5·nS` minutes: 4.5 min when one Standard customer is waiting, 2.5 min when five are. Rules 2 and 3 are unchanged (Premium first, otherwise Standard).

**Evidence.**
- I took every start from the queue in `data/events.csv` where both a Standard and a Premium customer were waiting at the instant an agent freed up (1091 decisions, days 1–15, all periods). Under the description's rule, 257 of the real decisions take the wrong customer. In all 257 the real system took a Standard customer whose wait was under 5 minutes (shortest observed: 2.56 min) while a Premium was waiting. Real decisions that took a Premium while S\* had waited 5 min or more: 0.
- The 5-minute rule as written classifies 834 of the 1091 decisions correctly (76%). A threshold on the Standard wait alone cannot fix this: the best single cut (3.5 min) gets 1006 of 1091, and Standard customers are taken at waits from 2.6 min up to 5 min, overlapping with Premium choices.
- The rule above classifies all 1091 decisions correctly. The best fit on the grid (`c` for `nS`, `T` for the threshold) gives `c = 0.5`, `T = 5` exactly, with a margin of about 0.01 min on both sides. Neighbouring values (`c = 0.45`, `T = 4.85`, or `c = 0.55`, `T = 5.15`) misclassify a few more decisions. Queue length of Premium customers has no effect (its fitted coefficient is about 0).
- Example, day 1, period 4, t = 6.885 min. Agent 1 frees up. Five Standard customers are waiting, the longest-waiting (customer 5, arrived 4.247) has waited 2.64 min, and Premium customer 12 (arrived 6.312) is waiting. The real system starts customer 5 (Standard). The description's rule starts customer 12 (Premium). Under the rule above the threshold is 5 − 0.5·5 = 2.5 min, so customer 5 is taken. This one decision changes the rest of period 4: customer 12 starts at 7.337 on Agent 3 in the real log, and the later starts and departures differ (see the event-level counts below).
- Effect on outputs. I replayed the round-1 simulator on every recorded period, with the recorded state, arrivals and service times as fixed inputs (`tmp/run_sim.py`, `tmp/probe_check.py`). It does not reproduce the real system:
  - 65 of 240 periods have different event logs; 1020 of 13 706 real events (starts, departures and arrivals) are not reproduced.
  - Outputs `y1` and `y2` differ in those 65 periods. Mean absolute error over all 240 periods: 0.17 min for `y1` and 0.13 min for `y2`. Examples (real, simulated):
    - day 1, period 4: `y1` 4.34 vs 4.55; `y2` 5.24 vs 5.79;
    - day 1, period 5: `y1` 23.34 vs 22.05; `y2` 4.92 vs 5.88;
    - day 3, period 10: `y1` 1.83 vs 0.86; `y2` 2.85 vs 3.31.
- Control. I changed only the threshold test in a scratch copy of the round-1 code (`tmp/probe/simulator_probe.py`), to `(t − arr(S*)) + 0.5·nS ≥ 5`, and replayed the same recorded periods. All 13 706 real events are reproduced, in all 240 periods, and all `y1`/`y2` values match the history exactly. The rest of the round-1 logic (completions before arrivals, the lowest-numbered idle agent, non-preemptive service, and the rule applied only when an agent frees up) is consistent with the data, as the control shows.

**What the rule should be.** Replace the fixed 5-minute test in rule 1 by: take S\* if `(t − arr(S*)) + 0.5 × nS ≥ 5`, where `nS` counts all Standard customers waiting, including S\*. The collector should check that this is the wording the decision maker would endorse, since the documents say 5 minutes. The data are clear that the 5-minute threshold alone is wrong, and the decision maker's note says to follow the evidence and record it in `conversation.md`.

## What I checked

- **Event logic, replay with recorded inputs.** The round-1 code was run on all 240 recorded periods with the recorded state, arrivals and service times. `model_log/round1.csv` matches this replay exactly for all 240 periods, so the log reflects the code as submitted.
- **Order of events.** With the rule corrected (control run), the event order reproduces the real log exactly, including completions before arrivals at the same instant and the lowest-numbered idle agent. The rule is applied only at the instant an agent frees up; no sign in the data of reconsidering waiting customers at other times.
- **Rules 2 and 3.** When only Premium customers were waiting, 1182 starts all took a Premium. When only Standard customers were waiting, 2301 starts all took a Standard. Both agree with the description.
- **Arrival rates.** `fit.py` computes `λ(type, p) = count / (15 × 30)`, as the description says. I recomputed the counts from `history.jsonl`: the rates in `params.json` match them for all 16 periods and both types.
- **Arrival process.** The fitted rates are constant within each period and the same on all days, as the description assumes. Daily totals show no drift: days 1–7 average 309 arrivals a day, days 9–15 average 299. I checked the count variance in two periods (4 and 12) against the Poisson mean: they are consistent with Poisson at this sample size (15 days). I checked the arrival-generation code by reading it (exponential gaps with mean 1/λ, first gap from `t_start`, nothing generated before `t_start`, zero rate gives no arrivals). I did not test it statistically.
- **Service requirements.** `mu` and `sigma` in `params.json` equal the mean and the population standard deviation of `ln(s)` over all 4574 `service` entries in the history (μ = 0.98872, σ = 0.46956). From the event log, service durations (depart − start, 4121 completed customers) are consistent with one lognormal: KS p = 0.93. Type and agent do not change it (mean ln duration: Premium 0.957, Standard 0.965; Agents 1, 2, 3: 0.959, 0.971, 0.953), and there is no difference between early and late days (Welch p = 0.44).
- **Residual service of customers in service at `t_start`.** The history states give `total` for every such customer, so the residual formula (conditional lognormal draw) was not exercised by the replay. I checked the code against the description formula by reading it: `_residual_total` implements `F = Φ((ln e − μ)/σ)`, `X = exp(μ + σ·Φ⁻¹(F + (1 − F)U))`, and the remaining time is `X − e`. Not tested numerically.
- **Outputs.** `y1` and `y2` are computed only from customers who start service in `[t_start, t_stop)`, and customers already waiting in the state are counted when they start. These match the history in the control run.

Scripts and scratch files are in `tmp/` (`check_choice.py`, `table.py`, `table2.py`, `grid.py`, `alt.py`, `run_sim.py`, `probe_check.py`, `inputs.py`).

VERDICT: PROBLEMS FOUND
