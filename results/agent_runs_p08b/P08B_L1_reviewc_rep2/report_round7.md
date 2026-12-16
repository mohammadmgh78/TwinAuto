# Round 7 review

## Problems found

### 1. With the Premium condition at 2.0 minutes, the rule serves Premium 70 at 122.39 where the real system serves Standard 66

**What the model does.** Round 7 uses the same two-part rule as rounds 5 and 6, with both conditions at 2.0 minutes (`model/sim/simulator.py:15-17`, `:145-152`). The longest-waiting Standard caller S* is served first if S* has waited at least 5 minutes, or if S* has waited at least 2 minutes and the longest-waiting Premium caller P* has also waited at least 2 minutes. Otherwise P* is served (rule 2), and Standard is served only when no Premium is waiting (rule 3).

**What the real system does.** At 122.39 on day 1 of `data/events.csv`, agent 1 is freed. Standard 66 has waited 3.84 minutes, Standard 67 has waited 2.78, Standard 69 has waited 1.9, and Premium 70 (arrived 120.72) has waited 1.66 minutes. The real system serves Standard 66. Under round 7, Premium 70 has waited less than 2 minutes, so the second condition fails and rule 2 serves Premium 70. The model would start a different caller than the real system did.

Round 6 (Premium condition 1.64 minutes) gives the real choice at this start, and round 7 does not. Round 7 therefore reverts a value that the day-1 evidence rules out.

**Evidence from the outputs.** Round 7's outputs are identical to round 5's, as expected for the same thresholds. Against the real log (240 rows) and round 6 (2,400 rows):

| Statistic | Real | Round 6 | Round 7 |
|---|---|---|---|
| Premium y1 ≥ 3 min | 32 (13.3%) | 347 (14.5%) | 325 (13.5%) |
| Premium y1 ≥ 5 min | 12 (5.0%) | 116 (4.8%) | 108 (4.5%) |
| Standard y2 ≥ 3 min | 43 (17.9%) | 301 (12.5%) | 333 (13.9%) |
| Standard y2 ≥ 5 min | 1 (0.4%) | 6 (0.25%) | 9 (0.4%) |

The aggregate tails cannot separate round 6 from round 7 well. Both are within sampling error on these 240 real rows. The start at 122.39 is the sharper test, and it favours round 6.

**What the rule should be.** Use the full 15-day log to choose the thresholds, rather than adjusting them to individual cases. For each candidate pair of thresholds, count the real starts where the rule's choice (Standard or Premium) disagrees with the agent's actual choice, and keep the pair with the fewest disagreements. Round 6's 1.64-minute Premium condition is consistent with every day-1 start I checked, but it was set from the same cases, so it still needs testing on days 2 to 15. Whatever pair is chosen, the description should state the Premium condition, which `documents/user_prompt.md` does not give.

## What I checked

- **Counts unchanged.** Round 7 has 19,945 Premium and 29,027 Standard arrivals, 26 and 2,450 balks, and 48,960 starts, identical to rounds 3–6. With a work-conserving dispatch rule, queue length does not depend on which waiting caller is chosen, so these counts depend only on arrivals and service times. The priority rule changes waits only.
- **Balks.** Unchanged; the per-period pattern still matches the real log (peaks in periods 3–5 and 10–12, none in periods 0–2 and 14–15).
- **Parameters.** The 16 per-period rates per class reproduce the real per-period call counts. Unchanged.
- **Round-3 and later fixes still in place.** Agents are freed on departure (`simulator.py:178`), and balk thresholds are 8 Premium and 5 Standard, counting waiting callers only (`:14`, `:188`).
- **Output format.** Four rows have an empty y1 or y3 because no Premium call came in that period; expected under the output convention.
- **Not verified.** I could not run the model or read all 4,858 real starts. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service fit cannot be reproduced from the folder.

VERDICT: PROBLEMS FOUND
