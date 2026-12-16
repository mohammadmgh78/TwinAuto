# Validation report, round 1

## Problems found

### 1. Standard patience threshold depends on the number of Standard customers waiting

**What the simulator does.** Rule 1 of the dispatch logic (`_choose_index` in `submission/round1/sim/simulator.py`) takes the earliest-arrived Standard customer only if it has waited at least a fixed 5 minutes (`STANDARD_PATIENCE = 5.0`). Otherwise a waiting Premium customer is taken first.

**What the real system does.** The threshold falls as the Standard queue grows. Let n_S be the number of Standard customers waiting at the moment an agent frees up, counting the earliest-arrived one. The freed agent takes the earliest-arrived Standard customer if that customer has waited at least

  threshold = 5 − 0.5 · n_S minutes,

otherwise it takes the earliest Premium customer if one is waiting, otherwise the earliest Standard customer. Rules 2 and 3 are as described.

**Evidence.**
- I reconstructed the queue at each of the 2,236 departures with a non-empty queue in `data/events.csv`, using the period-start states in `data/history.jsonl`. In 1,091 of them both a Premium and a Standard customer were waiting.
- With the fixed 5-minute rule, 257 of these 1,091 choices are wrong. In every one of them the real system took a Standard customer that had waited less than 5 minutes while a Premium customer was waiting. Examples: day 1, period 4, t = 6.885 min (agent 1 freed; Standard customer 5 had waited 2.64 min, Premium customer 12 had waited 0.57 min; 5 Standard customers were waiting, so threshold 2.5, and the real system took customer 5). Day 1, period 4, t = 7.336 min (agent 3 freed; Standard customer 7 had waited 2.67 min; 4 Standard customers were waiting, so threshold 3.0; the real system took Premium customer 12).
- Split by n_S, the waits at which the real system chose Standard and at which it chose Premium separate cleanly (no overlap):

| n_S (Standard waiting) | Standard chosen, min wait | Premium chosen, max Standard wait | Implied threshold | Cases: Standard / Premium |
|---|---|---|---|---|
| 1 | 4.64 | 4.45 | in (4.45, 4.64] | 30 / 292 |
| 2 | 4.01 | 3.99 | in (3.99, 4.01] | 103 / 214 |
| 3 | 3.52 | 3.49 | in (3.49, 3.52] | 132 / 109 |
| 4 | 3.01 | 2.99 | in (2.99, 3.01] | 95 / 36 |
| 5 | 2.56 | 2.46 | in (2.46, 2.56] | 50 / 5 |
| 6 or more | 3.02 (n_S=6), larger for more | none | see below | 25 / 0 |

  The implied thresholds are 4.5, 4.0, 3.5, 3.0, 2.5, which is 5 − 0.5·n_S. Under this rule all 1,091 decisions are reproduced. Other candidates do worse: a threshold on the total queue length gives 867 of 1,091, and any fixed threshold on the Standard wait alone gives at most 1,006 of 1,091.
- For n_S of 6 or more the data show no Premium choice while a Premium was waiting, and every Standard choice had a wait of at least 3.02 min. So the data fit the formula (threshold ≤ 2.0 for n_S = 6) but do not pin it down. The linear form is the simplest rule that fits n_S = 1 to 5 exactly.
- Effect on the simulator: I replayed all 240 recorded periods with the recorded state, arrivals and service times. As submitted, 65 periods give a different event log from `data/events.csv`, and those same 65 periods give different y1/y2 from the recorded values (the same 65 periods that differ in `model_log/round1.csv`). With only Rule 1 changed to the threshold above (done in a scratch copy, the submission was not modified), all 240 periods reproduce the real event log (same events, customers, agents, types and times within 1e-5) and all y1/y2 values.

**What the rule should be.** Rule 1: if the earliest-arrived Standard customer has waited at least 5 − 0.5 × n_S minutes at time t, where n_S is the number of Standard customers in the queue at t (including that customer), take it. Rules 2 and 3 unchanged. The collector should state the form for n_S of 6 or more, which the data do not settle.

## What I checked

- **Event ordering and idle-agent rule.** For all 2,338 customers who start service on arrival, the lowest-numbered idle agent was chosen, and no customer was queued while an agent was idle. Starts from the queue all happen at a departure time. Departures are processed before arrivals at the same time, as the description says. (Checked from the logs with the period-start busy state taken from `history.jsonl`.)
- **Rules 2 and 3.** Given the threshold correction above, every choice in the data agrees with Premium-first when no Standard is past threshold, and with the earliest Standard when no Premium is waiting. The chosen customer was always the earliest-arrived one of its class (0 exceptions for both classes).
- **Replay of the simulator.** Replaying all 240 periods with recorded state, arrivals and service gives the same event log as the real system after the threshold fix (see above). The round-1 model log `model_log/round1.csv` agrees with my replay of the submitted code.
- **Service-time model.** The lognormal fit (μ = 0.9887, σ = 0.4696, from all 4,574 recorded requirements) passes a Kolmogorov–Smirnov test on the logs (p = 0.97), with near-zero skew and excess kurtosis. Mean log service by period lies between 0.94 and 1.03, with no clear trend. Within-period departures show similar mean log service for Premium (0.957) and Standard (0.965) and for agents 1, 2 and 3 (0.953 to 0.971). This comparison uses only services that end in the same period, so it is indicative only. The description's one-distribution-for-all assumption is not contradicted.
- **Remaining-service draw for customers in service at t_start.** Tested the code path with requirement not given (not exercised by the recorded replay): for elapsed times 0.5, 2.0 and 4.0, the draws are always at least the elapsed time and match the lognormal conditioned on exceeding it (KS p = 0.46, 0.93, 0.86). The e = 0 case matches the unconditioned lognormal.
- **Arrival rates.** The fitted rate per type and period is the total count divided by 15 days × 30 minutes, as described. Day-to-day variance/mean of counts per period ranges from 0.4 to 1.6 for 15 days, which is consistent with Poisson but too few days to test firmly. I did not test within-period rate variation.

VERDICT: PROBLEMS FOUND
