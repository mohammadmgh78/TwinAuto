# Validation report, round 1

Scope: `description/round1.md`, `submission/round1/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round1.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/`.

## Problems found

### 1. Standard-wait threshold is not a fixed 5 minutes; it falls as the number of waiting Standard customers rises

- **Simulator:** rule 3a is applied with a fixed threshold: the agent takes S* (the earliest-arrived Standard customer) if `t − arr(S*) ≥ 5`, whatever the queue contains (`simulator.py`, `_choose`, line 31).
- **Real system:** the threshold depends on `nS`, the number of Standard customers waiting in the queue at that instant (including S*). The agent takes S* if `t − arr(S*) ≥ 5 − 0.5 × nS`. Otherwise it takes the earliest Premium customer if one is waiting, and otherwise S*.
- **Evidence:** I took every instant in `data/events.csv` where an agent became free (a departure followed by a start on the same agent at the same time) and the queue held both a Premium and a Standard customer. There are 1,091 such choices: 435 took Standard and 656 took Premium. For each value of `nS` the choices separate on S*'s wait with a clean cut-off:

  | nS (Standard waiting) | Premium chosen, largest S* wait | Standard chosen, smallest S* wait | Cut-off implied by `5 − 0.5·nS` |
  |---|---|---|---|
  | 1 | 4.45 | 4.64 | 4.5 |
  | 2 | 3.99 | 4.01 | 4.0 |
  | 3 | 3.49 | 3.52 | 3.5 |
  | 4 | 2.99 | 3.01 | 3.0 |
  | 5 | 2.46 | 2.56 | 2.5 |

  No single fixed threshold separates the choices. The best fixed threshold (3.5 min) gets 1,006 of 1,091 right, and the 5-minute rule gets 834 right. Of the 435 Standard choices, 257 were made with S* waiting less than 5 minutes (minimum 2.56), which the simulator cannot produce.
- **Example:** day 1, period 4, t = 6.884954. Agent 1 becomes free. The queue holds Standard customers 5, 7, 8, 9, 10 (nS = 5) and Premium customer 12. S* = customer 5, who arrived at 4.247 and has waited 2.64 min. The real system takes customer 5 (threshold 2.5). The simulator waits for 5 minutes, so it takes Premium 12 (rule 3b). The two logs diverge at this point.
- **Effect on the round-1 log:** of 240 periods, 65 contain at least one event that differs from the real log (1,020 event rows). For 130 period-outputs (`y1`/`y2`) the simulator's value differs from the recorded one by up to 3.49 min.
- **Verification of the rule:** I replayed all 240 recorded periods with the recorded state, arrivals and service requirements (`tmp/replay.py`). With the threshold changed to `5 − 0.5·nS` and nothing else changed (`tmp/sim_patched.py`), every event (time, type, customer, agent) and every `y1`/`y2` matches the recorded data in all 240 periods. The round-1 code gives 65 mismatching periods.
- **Rule:** when an agent becomes idle at t and the queue is not empty: let nS be the number of Standard customers in the queue at t. If `t − arr(S*) ≥ 5 − 0.5 × nS`, take S*. Otherwise take the earliest-arrived Premium customer if one is waiting, and otherwise S*.
- **Open point:** the data constrain the rule only for nS ≤ 5. For nS ≥ 6 the formula gives a threshold of 2 minutes or less. The 25 choices with nS ≥ 6 all took Standard with S* waiting at least 3.02 minutes, so the data are consistent with the formula but do not confirm it there. The collector should decide whether to keep the formula for nS ≥ 6 or state the rule as observed for nS ≤ 5.

### 2. Service requirements are not exponential; the fitted `mu` is correct for the exponential model but the model is wrong

- **Simulator and description:** every service requirement is drawn from an exponential distribution with rate `mu` (`simulator.py` line 112; `fit.py` gives `mu` = 0.33318 per minute). Remaining service for customers in progress is also drawn from this exponential (`simulator.py` line 141).
- **Real system:** the service requirements in `history.jsonl` (4,574 values, full requirements, not truncated) are far from exponential.
  - Coefficient of variation 0.50. An exponential has 1.
  - Minimum 0.42 min, maximum 16.4 min. Empirical quantiles at 10/25/50/75/90/99%: 1.48 / 1.97 / 2.68 / 3.69 / 4.88 / 8.26. The exponential with the same mean gives 0.32 / 0.86 / 2.08 / 4.16 / 6.91 / 13.82.
  - Kolmogorov–Smirnov test against the exponential (with the mean estimated from the data): p ≈ 0.
  - Kolmogorov–Smirnov test against a gamma fit: p ≈ 4×10⁻⁶. Against a lognormal fit: p ≈ 0.97.
  - The distribution does not change by customer type (Standard mean 2.995, Premium mean 3.01), by agent (3.00 / 3.04 / 2.96) or by period (period means 2.83–3.13). So one shared distribution is the right structure; only its shape is wrong.
- **Rule:** draw every service requirement from a lognormal distribution with log-mean μ = 0.988 and log-standard-deviation σ = 0.470 (median 2.69 min, mean 3.0 min), shared by both types and all agents. Fit these two parameters by maximum likelihood on the logarithms of the recorded service requirements. Under this model the mean is about 3.0 minutes, close to the value the round-1 fit already gives.
- **Consequence for remaining service (description, input model 4):** the memoryless argument that justifies a fresh draw for customers in progress holds only for the exponential. For a lognormal, a customer with elapsed service e has remaining service drawn from the lognormal conditioned on being larger than e. The description and the simulator should use this conditional draw when `total` is not given. I have not checked this against data, because the fixed-input replay never draws remaining service; the collector should decide how to specify it.
- **Scope of this check:** the replay in problem 1 gives the recorded service requirements to the simulator, so it cannot test the service model. The distribution evidence above comes from the data directly. I did not measure how much the choice changes predicted waits; the free-running check (below) is too noisy to settle that.

## What I checked

- **Rule logic in code (`simulator.py`):**
  - Arrival rule (rule 1): lowest-numbered idle agent; otherwise join the queue. Correct.
  - Departures before arrivals at the same instant, departures in agent order, Premium before Standard on arrival ties (rule 5). Correct.
  - Queue kept in arrival order, Premium chosen as the earliest-arrived Premium (3b), and Standard as S* when no Premium is waiting (3c). Correct.
  - Waits are measured from arrival to service start, including customers who were already queued at the window start (rule 6). Correct.
  - `y1` and `y2` are NaN when no customer of that type starts service, and use the window `[t_start, t_stop)`. Correct.
  - Customer ids follow the interface (queue −1, −2, …; agents −100, −101, −102; arrivals 0, 1, … in time order with Premium first on ties). Correct, and the replay agrees with the logged ids.
  - Fixed arrival and service inputs are used exactly as given. Correct.
- **Round-1 log (`model_log/round1.csv`):** I reran the submitted simulator on the recorded inputs for all 240 periods. Its events match the round-1 log in every period (up to rounding of the 6-decimal times), so the log reflects this code.
- **Window handling:** I split each of the 240 periods at 7.5, 15 and 22 minutes, using the simulator's own state at each cut as the next start. The concatenated events matched the single-window run in all 720 cases, for both the round-1 code and the patched rule.
- **Fitting code (`fit.py`):** `lambda_P[p]` and `lambda_S[p]` are the arrival counts in period p divided by (days × 30), with days = distinct day values. `mu` is the number of service requirements divided by their sum. These match the description and reproduce the counts in `params.json` (15 days, 4,574 requirements, sum 13,728.2 min).
- **Arrival model:** the variance-to-mean ratio of daily arrival counts within each period is between 0.44 and 1.58 for both types (1 for a Poisson process), so Poisson arrivals with constant rate per period are consistent with the data.
- **Free-running check:** for each recorded period I ran the round-1 simulator 150 times from the recorded state with simulated arrivals and service. The mean of the simulated `y` values is close to the recorded totals (sum over periods: Premium 285 simulated vs 303 recorded with the patched rule, against 251 with the round-1 rule; Standard 250 vs 258, against 278). With only one recorded realisation per period this check is too noisy to confirm or reject either rule; it is reported only for completeness.

VERDICT: PROBLEMS FOUND
