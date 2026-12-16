# Validation report, round 1

Scope: `description/round1.md`, `submission/round1/sim/` (simulator.py, fit.py, params.json), `model_log/round1.csv`, checked against `data/events.csv` and `data/history.jsonl` (days 1–15, 240 periods). Scratch work is in `tmp/`.

## Problems found

### 1. Standard override threshold is not 5 minutes on the Standard customer's wait alone

- **What the simulator does:** when an agent becomes free and both types are waiting, it takes the earliest-arrived Standard customer S* if `t − arr(S*) ≥ 5`, and otherwise the earliest Premium customer (description rules 1 and 2).
- **What the real system does:** I reconstructed all 2,236 agent-choice decisions in the real log (queue state rebuilt from the recorded state and the events; the reconstruction has no inconsistencies). Of these, 1,091 had both a Standard and a Premium customer waiting. Let `w` = wait of S* at the decision and `N_S` = number of Standard customers waiting at that instant (S* included). The agent took the Standard customer exactly when

  `w + N_S / 2 ≥ 5`

  This separates all 1,091 decisions with no exception. The smallest value among Standard choices is 5.0085 and the largest among Premium choices is 4.9916. The rule in the description is wrong in 257 of the 1,091 decisions (23.6%). All 257 are cases where the real agent took a Standard customer who had waited less than 5 minutes (as little as 2.56). There is no case where the description's rule would take a Standard customer and the real agent took a Premium one.
- **Examples:**
  - Day 1, period 4, t = 6.884954, agent 1. S5 had waited 2.64 min with 5 Standard customers waiting, and Premium 12 (arrived 6.31) was also waiting. The real agent took S5 (2.64 + 5/2 = 5.14 ≥ 5). The description takes P12.
  - Day 3, period 4, t = 7.425440. S-customer waited 4.71 min with only one Standard customer waiting. The real agent took the Standard (4.71 + 1/2 ≥ 5). The description takes the Premium customer (4.71 < 5). There are 8 such cases with one Standard waiting and wait in [4.5, 5).
  - Day 1, period 4, t = 7.336360, agent 3. S7 had waited 2.67 min with 4 Standard customers waiting. The real agent took Premium 12, which both the new rule (2.67 + 2 < 5) and the description predict.
- **Effect on the simulator:** the builder's simulator, run from each recorded state with the recorded arrivals and service times, reproduces the real event sequence in only 175 of 240 periods. The other 65 differ, for example days/periods (1,4), (1,5), (1,6), (1,7), (2,3), (3,1), (3,3). In (1,5) the simulator gives y1 = 22.05 and y2 = 5.88, against the recorded 23.34 and 4.91; in (1,6) it gives y1 = 22.86 and y2 = 6.36, against the recorded 24.62 and 4.50.
- **What the rule should be:** when an agent becomes free at time t, let S* be the Standard customer who arrived earliest and N_S the number of Standard customers waiting (including S*). If `(t − arr(S*)) + N_S / 2 ≥ 5`, the agent takes S*. Otherwise, if a Premium customer is waiting, the agent takes the earliest-arrived Premium customer; otherwise it takes S*. Everything else stays as in the description.
  - I checked this rule in scratch code: with it in place of the description's step 1, all 240 periods reproduce the real event sequence exactly (same customers, agents and times), and y1 and y2 match the recorded values in every period.
  - I have not identified the mechanism behind the factor 1/2 on N_S. The fit is exact on this data but it is an empirical rule, not a derivation. The collector should confirm it with the decision maker if possible. The decision maker's note says to follow the evidence where the documents are contradicted.

### 2. Service requirements are not exponential (input model)

- **What the simulator does:** service requirements are drawn from an exponential distribution with μ = 0.33318 per minute (mean 3.00 min). `fit.py` computes μ = n / Σ(service). The remaining service of a customer in service without a recorded requirement is drawn afresh from the same exponential, on the basis that the exponential is memoryless.
- **What the real system does:** the 4,574 service requirements in `history.jsonl` are not exponential:
  - Coefficient of variation is 0.499 (exponential: 1).
  - KS test against the exponential with the fitted mean gives D = 0.294, p ≈ 0.
  - Quantiles: 5% 1.26, 25% 1.97, median 2.68, 75% 3.69, 95% 5.82.
  - A lognormal fits well. With log-mean 0.9887 and log-SD 0.4696 (both from the log of the recorded values), the mean is 3.001 and the KS test gives D = 0.007, p = 0.97. A gamma fit is rejected (D = 0.038, p ≈ 4·10⁻⁶).
  - The shape does not differ by type (KS Premium vs Standard, p = 0.70) or by agent (agent 1 vs 2, p = 0.43; agent 1 vs 3, p = 0.91). Mean by period ranges from 2.8 to 3.1 with no clear trend.
- **Effect:** with recorded arrivals and recorded state, drawing service from the simulator's model and summing the waiting of all starts over the 240 periods (30 replications each) gives simulated/recorded total waiting ratios of:

  | Simulator | Premium | Standard |
  |---|---|---|
  | As submitted (wrong threshold, exponential) | 0.83 | 1.07 |
  | Corrected threshold, exponential service | 0.92 | 0.97 |
  | Corrected threshold, lognormal service | 1.00 | 0.99 |

  A predictive check (for each period, where the recorded y1/y2 fall in the distribution of 200 simulated values, with ties counted at mid-rank) gives a share of periods outside the 5–95% range of 1–3% for exponential service (ideal 10%). This means the exponential predictive intervals are too wide. For lognormal service it is 12% for y1 and 9% for y2. The same check with service resampled directly from the recorded values gives 12% and 8%, so the lognormal matches the data.
- **What the rule should be:** draw each new service requirement from a lognormal distribution with log-mean 0.9887 and log-SD 0.4696 (mean 3.00). `fit.py` should estimate these two numbers as the mean and standard deviation of the logs of the recorded `service` values, rather than μ = n / Σ. The decision maker's document says exponential, but the data contradict it, so the collector should record this change.
  - For a customer already in service with no recorded requirement, the remaining time cannot be drawn "afresh" from the same distribution, because a lognormal has memory. It must be drawn from the lognormal conditioned on exceeding the elapsed service time. Recorded states give the requirement, so this does not affect the recorded-state tests above.
- Both fits are in-sample (the same 15 days are used for the fit and the check). I did not have a holdout period.

## What I checked

- **Event logic, all 240 periods:** I replayed each period from its recorded state with its recorded arrivals and service times. Once the Standard rule in problem 1 is corrected, the event sequence (times, event types, customer ids, agents, types) and the y1/y2 outputs match the recorded data exactly in every period. This covers: departures processed before arrivals at the same instant, departures in agent order, arrivals of the same instant with Premium first, the lowest-numbered idle agent taking an arrival, first-in-first-out within type, carry-over of queue and in-service customers across periods, and the customer id numbering.
- **Window splitting:** running a period as [0, 13.7) followed by [13.7, 30) from the state at 13.7 reproduces the whole-period event sequence in all 240 periods (the builder's code). The mechanics for partial windows are therefore consistent.
- **Queue and idle-agent consistency in the data:** whenever a customer arrived in the real log, the queue was empty unless every agent was busy. Whenever the queue was non-empty at a departure, the log has a start on that agent at the same instant.
- **Arrival model (no problem found):**
  - Fitted rates equal counts divided by (30 × 15) (for example Premium period 0: 56 / 450 = 0.1244).
  - Dispersion of counts over the 15 days: variance/mean ranges from 0.6 to 1.6 across periods, consistent with Poisson.
  - Within-period timing is homogeneous: 5-minute bins are consistent with a uniform split (Premium chi-square p = 0.22; Standard p = 0.76). Interarrival CV is 1.04.
  - Daily totals are plausible (Premium 108–141 per day; Standard 164–199).
- **Service mean fit:** the fitted mean (3.00 min) matches the recorded data, and the same mean holds for each type, agent and period. Only the distribution family is wrong.
- **Fit code (`fit.py`):** reads only `history.jsonl`, uses the counts and sums it should, and has the right formula for the exponential case. The distribution-family and remaining-service issues above are the only problems in it.

VERDICT: PROBLEMS FOUND
