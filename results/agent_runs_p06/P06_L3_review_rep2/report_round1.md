# Validation report, round 1

Checked: `description/round1.md`, `submission/round1/sim/` (simulator.py, fit.py, params.json), `model_log/round1.csv`, against `data/events.csv` and `data/history.jsonl` (days 1–15). Scratch scripts are in `tmp/`.

## Problems found

### 1. Premium customers are taken in the wrong order (earliest-arrived, not most recently called)

- **Simulator:** when no Standard customer is overdue, the freed agent takes the waiting Premium customer with the **latest** arrival time (`simulator.py:185-189`, the loop keeps the last Premium index). The description says the same (`description/round1.md:28`).
- **Real system:** the freed agent takes the waiting Premium customer with the **earliest** arrival time.
- **Evidence:**
  - 198 of 198 completion decisions with two or more Premium customers waiting and no Standard customer waiting 2 minutes or more chose the earliest-arrived Premium. None chose the latest.
  - 273 of 273 decisions with only Premium customers waiting chose the earliest-arrived one.
  - 307 of 307 decisions where a Standard customer had waited under 2 minutes chose the earliest-arrived Premium.
  - Example, day 1, period 4, t = 22.451, Agent 3: Premium 14 (arrived 8.574) and Premium 31 (arrived 21.836) were both waiting. The real log starts Premium 14. The rule in the description would start Premium 31.
  - Overall, over the 2236 completions that found customers waiting, the description's rule (5 minutes, latest Premium) matches 1594 (71%). The same 5-minute rule with the earliest Premium matches 1979 (88.5%). The 3.5-minute threshold of Problem 2 with the earliest Premium matches 2151 (96%).
- **Rule should be:** among the waiting Premium customers, take the one with the earliest arrival time (first come, first served within Premium).

### 2. The Standard override threshold is about 3.5 minutes, not 5 minutes

- **Simulator:** `WAIT_LIMIT = 5.0` (`simulator.py:20`), with the Standard customer who has waited longest taken when `t − arrival ≥ 5` (`simulator.py:181-183`). The description says the same (`description/round1.md:27`).
- **Real system:** a Standard customer who has waited at least about 3.5 minutes is taken first, when a Premium customer is also waiting.
- **Evidence** (from the real log, using the Premium rule of Problem 1):
  - Threshold 5 minutes matches 1979 of 2236 decisions (88.5%), so 257 decisions are wrong.
  - Threshold 3.5 minutes matches 2151 of 2236 (96.2%). Thresholds from 3.5 to 4.0 all match about 2134–2151, so the data support a value in that range. The best-fitting value is 3.5.
  - Where the longest-waiting Standard customer had waited 5 minutes or more and a Premium was waiting, the real log took the Standard in 178 of 178 cases. Where it had waited under 2.5 minutes, the Premium was taken in every case.
  - Example, day 1, period 4, t = 20.724, Agent 2: Standard 22 had waited 4.74 minutes and a Premium was waiting. The real log took Standard 22. Under the 5-minute rule the Premium should have been taken.
  - The cut is the same for every agent (3.5 minutes each), in every period block, and in every day: the best threshold per group is 3.3–4.5 minutes.
- **Unexplained residual, open:** 85 of 2236 decisions (3.8%) are still not explained by any threshold on the waits. Examples: day 1, period 4, t = 6.885, Agent 1, the real log took Standard 5 (waited 2.64 minutes) while Premium 12 (waited 0.57 minutes) was waiting. Day 1, period 5, t = 2.812, Agent 2, the real log took Premium −2 (its Standard rival had waited 3.59 minutes). I tested linear rules in both waits, and rules using the number of Premium or Standard customers waiting, agent, period and day. None of them does better than the single cut at 3.5. The collector should know that this part of the rule is not yet identified.
- **Rule should be:** a waiting Standard customer who has waited at least about 3.5 minutes (fitted; not a round-number rule in the documents) is taken first; otherwise the earliest-arrived Premium customer; if no Premium is waiting, the earliest-arrived Standard customer.

### 3. Service times are not exponential; they are lognormal

- **Simulator:** service requirements are exponential with one rate μ = 0.3332 per minute (`fit.py:58`; `simulator.py:158` draws from it). The description says the same (`description/round1.md:47`).
- **Real system:** service requirements fit a lognormal distribution with log-mean 0.9887 and log-standard-deviation 0.4696 (maximum likelihood). The mean is 3.00 minutes and the coefficient of variation is 0.50. The exponential has a coefficient of variation of 1.0.
- **Evidence** (all 4574 service requirements in `history.jsonl`):
  - Exponential fit: Kolmogorov–Smirnov D = 0.294, p ≈ 0. Rejected.
  - Gamma fit: D = 0.038, p ≈ 4×10⁻⁶. Rejected.
  - Lognormal fit: D = 0.007, p = 0.97. Not rejected.
  - Quantiles (minutes), 10% / 50% / 90%: real 1.48 / 2.68 / 4.88; exponential with the same mean 0.31 / 2.02 / 6.7. The real data have no requirement below 0.42 minutes, and the exponential puts about 10% of its mass below 0.3 minutes.
  - The shape is the same for Premium and Standard customers (two-sample KS p = 0.91), for each agent (means 2.96–3.04), and for each block of periods (means 2.95–3.03). So a single lognormal is the right model for all of them.
- **Rule should be:** each service requirement is drawn from a lognormal distribution with the fitted log-mean and log-standard-deviation, the same for every type, agent and period. `fit.py` should estimate those two numbers from the `service` lists of `history.jsonl`, and `simulator.py` should draw from that distribution.
- **Scope of this finding:** the recorded-input replay uses the recorded service times, so this problem does not show up as a mismatch in that replay. It does affect every run that draws service times, such as the free runs the decision maker will use for forecasts.

## What I checked

- **Event mechanics match the description:**
  - In the 143 periods where the simulator's log matches `events.csv` exactly, the order of arrivals, service starts and departures agrees. The 97 periods that differ are discussed under "Recorded-input replay" below.
  - Completions are processed before arrivals at the same instant, and arrivals go to the lowest-numbered free agent. These match the description and the data.
  - No arrival found a free agent while customers were queued, in either the real log or the simulator.
  - Customer ids, the initial queue and the in-service states match `history.jsonl` and `events.csv`.
- **Outputs:** `y1` and `y2` from `history.jsonl` equal the mean waits recomputed from `events.csv` in all 240 periods. The simulator's `y` is compared with these below.
- **Recorded-input replay of round 1:** the simulator's event log differs from `events.csv` in 97 of 240 periods, and its `y1`/`y2` differ from the history in 70 periods. Every divergence I traced is a choice of which customer starts service after a completion.
  - In a scratch copy (not sent to the builder), with only the Premium rule changed to earliest-arrived and the Standard threshold set to 3.5 minutes, the event logs differ in 50 periods and the `y1`/`y2` values in 50 periods. In all 50, the first difference is which customer starts service. These are the choices behind the open residual in Problem 2.
- **Window splitting:** running a period as `[0, 15)` and then `[15, 30)` from the returned state, with fixed inputs, reproduces the full-period run in all 240 periods.
- **Free runs:** 480 simulated periods show no double-booked agent.
- **Standard choice when no Premium waits:** the Standard customer taken is always the one who has waited longest (872 of 872 cases). This part of the description is right.
- **Arrival model:**
  - Recorded arrivals per day match the fitted rates exactly (122.5 Premium and 182.5 Standard per day in total).
  - Within each period, the first and second 15 minutes do not differ systematically (one of 32 tests is below 0.05, which is expected by chance).
  - The inter-arrival coefficient of variation is 1.07, which is consistent with Poisson arrivals.
  - The rate-per-period MLE in `fit.py` is correct.
- **Service rate arithmetic:** `fit.py` computes n / Σ correctly, and the result (μ = 0.3332) is right for an exponential. The problem is the distributional form (Problem 3), not the arithmetic.

VERDICT: PROBLEMS FOUND
