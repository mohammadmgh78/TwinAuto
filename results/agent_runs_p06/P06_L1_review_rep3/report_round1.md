# Review of round 1

## Problems found

### 1. Dispatch rule 1 uses a fixed 5-minute threshold; the real threshold falls by 0.5 minute for each Standard customer waiting

**Simulator does:** when an agent becomes free, it takes the earliest-arrived Standard customer S* if `w(S*) >= 5` (`submission/round1/sim/simulator.py`, `_pick`, `WAIT_LIMIT = 5.0`). Otherwise it takes the earliest Premium customer, and otherwise S*.

**Real system does:** the Standard threshold depends on how many Standard customers are waiting at that instant. Let `n_S` be the number of Standard customers in the queue at `t`, counting S* (the departing customer is not in the queue). The agent takes S* if

    w(S*) >= 5 − 0.5 · n_S

and otherwise takes the earliest Premium customer if one is waiting, and otherwise S*. The rest of the rule (rule 2 and rule 3, the instant of checking, and the order of processing at one instant) is as described.

**Evidence:**

- I rebuilt the queue at every dispatch decision from `data/events.csv` and the queue state in `data/history.jsonl`. There are 2236 decisions where an agent freed up and the queue was non-empty. The description's rule (threshold 5) reproduces 1979 of them (88.5%). All 257 violations are of one kind: a Standard customer is taken while a Premium customer is waiting, and the Standard customer has waited only 2.56 to 4.97 minutes. There is no case of a Premium customer taken while S* has waited 5 minutes or more.
- Among the 1091 decisions with both a Standard and a Premium customer waiting, the decision is a function of `(w(S*), n_S)`, with no errors, when the threshold is a function of `n_S`. The feasible threshold intervals (S* taken iff `w(S*) >= T`) are:

  | n_S | feasible T (minutes) | 5 − 0.5·n_S |
  |---|---|---|
  | 1 | (4.45, 4.64] | 4.5 |
  | 2 | (3.99, 4.01] | 4.0 |
  | 3 | (3.49, 3.52] | 3.5 |
  | 4 | (2.99, 3.01] | 3.0 |
  | 5 | (2.46, 2.56] | 2.5 |

  The rule `w(S*) >= 5 − 0.5·n_S` gives 0 errors over the 1091 decisions. The same fit using the number of Premium customers waiting instead of `n_S` does not separate the decisions (errors at every threshold). Changing the slope to 0.4 or 0.6 gives 50 or 47 errors, and the constant 5 gives 97 or more.
- Example: day 1, period 4, t = 6.885. Agent 1 frees up. One Standard customer (id 5, arrived 4.247) has waited 2.64 minutes; Premium customer 12 (arrived 6.312) is waiting. There are 5 Standard customers in the queue, so the threshold is 2.5 and the real system takes customer 5 (`start,5,S,1`). The simulator takes customer 12. The simulator's event log differs from `events.csv` from t = 6.885 onward.
- Simulator output against recorded output: I replayed all 240 periods with the recorded state, arrivals and service times (`fixed` inputs). The builder's simulator reproduces `y1` and `y2` in only 175 periods. The other 65 are off, sometimes by a lot, for example:
  - day 1, period 4: simulated y1 = 4.55, recorded 4.34; y2 = 5.79, recorded 5.24
  - day 1, period 5: simulated y1 = 22.05, recorded 23.34
  - day 10, period 12: simulated y1 = 11.19, recorded 14.68
- The same 65 periods have event sequences that differ from `events.csv`. `model_log/round1.csv` is consistent with the current simulator (I re-ran it and got identical logs), so the log is faithful to the code and the problem is in the rule.
- A check of the fix: I made a copy in `tmp/patched/` with the one change `WAIT_LIMIT - 0.5 * nS` (where `nS` counts Standard customers in the queue, and is used in rule 1 only). With this change, all 240 periods reproduce the recorded `y1` and `y2` exactly, and the simulated event sequences match `events.csv` in all 240 periods. The submission itself is unchanged.

**What the rule should be:** rule 1 in the description should read: "If S* exists and `w(S*) >= 5 − 0.5 · n_S` minutes, where `n_S` is the number of Standard customers waiting at `t`, including S*, the agent takes S*." Rules 2 and 3 stay the same. The description should state the formula, not only "at least 5 minutes", and the builder must use the number of waiting Standard customers at the instant of dispatch.

## What I checked

- **Documents and description:** the description matches the decision maker's note on all points except the threshold in problem 1. The description's queue, agent, service, and checking-instant rules match the event log apart from that threshold.
- **Dispatch logic, ties and processing order:** with the threshold fix in problem 1, the event log reproduces `events.csv` exactly in all 240 periods, including simultaneous departures and arrivals, agent numbering, customer ids (negative ids for the carried-over queue and agents, arrivals numbered from 0), and the order of starts and departures. The arrival-rule and departure-first ordering in `simulate_period` are correct as far as the data show. I did not separately test the Premium-first tie-break at equal arrival times.
- **Output definitions:** `y1` and `y2` are the mean waits of customers whose service starts in the period. The builder's code computes them correctly for whole periods, and the recorded `y1` and `y2` match with the threshold fix.
- **Arrival model:** Poisson with one rate per type and per period is consistent with the data. The variance-to-mean ratio of the per-period counts across the 15 days is 1.03 for Premium and 0.99 for Standard. Arrival times are uniform within the period (KS p = 0.68 for Premium, 0.69 for Standard). The first-half share is 0.49 and 0.50. The fitted rates equal counts / (30 × 15): for example, Premium period 0 = 3.73 / 30 = 0.1244, which matches `params.json`.
- **Service model:** lognormal with no shift fits. The ln of the 4574 service requirements has skew −0.01, excess kurtosis 0.14, and a KS p-value of 0.97 against a normal. The fitted `mu = 0.98872` and `sigma = 0.46956` match the data (`fit.py` uses divisor n, as specified). Service distributions do not differ by type (ln mean 0.957 Premium, 0.965 Standard) or by agent (0.953 to 0.971), and the differences are within sampling error. The same holds across periods.
- **Remaining service of customers in progress at period start:** using the recorded totals for the 436 customers in service at period starts, the conditional probability `(F(total) − F(elapsed)) / (1 − F(elapsed))` is uniform (KS p = 0.32). So the conditional-inversion model in the description is consistent with the data. The builder's `_remaining_total_given_elapsed` implements it.
- **Limits of this check:** I did not test partial windows (`t_start` > 0 or `t_stop` < 30), and I did not test `fixed` inputs set to `None` (simulated arrivals or service) against the data beyond the parameter checks above. Those code paths were only read, not run against recorded windows.

VERDICT: PROBLEMS FOUND
