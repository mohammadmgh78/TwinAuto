# Round 6 review

## Problems found

### 1. The dispatch rule is fitted to two day-1 cases and has not been checked against the full log; the Standard wait tail is still short

**What the model does.** Round 6 uses the same two-part rule as round 5, with the Premium condition set to 1.64 minutes (`model/sim/simulator.py:15-17`, `:145-148`). The longest-waiting Standard caller S* is served first if S* has waited at least 5 minutes, or if S* has waited at least 2 minutes and the longest-waiting Premium caller P* has waited at least 1.64 minutes. Otherwise P* is served (rule 2), and Standard is served only when no Premium is waiting (rule 3).

**What the evidence shows.**

- **The rule matches every day-1 start I checked.** That includes the two cases that round 5 got wrong or left undecided. At 118.01, Premium 64 (waited 1.52 min) is served over Standard 61 (waited 3.70): the Premium condition is not met. At 122.39, Standard 66 (waited 3.84) is served over Premium 70 (waited 1.66): the Premium condition is met. The other cases I checked (Standard 61, 62, 63 at 119.93–122.24 with waits over 5 minutes; Standard 69, 71, 72, 74, 79 and 89 with waits of 2 minutes or more and a Premium waiting; Premium 55 over Standard 57 at 110.66; Standard 42, 43, 50 and 57, 59, 60 served with no Premium waiting) also agree.
- **But 1.64 was set from those same two cases.** The bracket for the Premium threshold came from 118.01 and 122.39 on day 1 alone. Nothing here tests it on days 2 to 15. The value 1.64 is therefore fitted, not estimated from the full log, and the rule's agreement with day 1 is not evidence that it holds on other days.
- **The Standard wait tail is still a little short.** The period-level comparison (2,400 model rows against 240 real rows):

| Statistic | Real | Round 5 | Round 6 |
|---|---|---|---|
| Premium y1 ≥ 3 min | 32 (13.3%) | 325 (13.5%) | 347 (14.5%) |
| Premium y1 ≥ 5 min | 12 (5.0%) | 108 (4.5%) | 116 (4.8%) |
| Standard y2 ≥ 3 min | 43 (17.9%) | 333 (13.9%) | 301 (12.5%) |
| Standard y2 ≥ 5 min | 1 (0.4%) | 9 (0.4%) | 6 (0.25%) |

Round 6 matches the Premium tails and the Standard ≥5 tail. It is about 5 percentage points below the real Standard ≥3 tail. With 240 real rows the standard error is about 2.5 points, so the gap is roughly 2 to 2.5 standard errors. That is weak evidence on its own, but it points the same way as round 4's overshoot: the Premium condition, or the Standard threshold, is making Standard callers wait slightly less than the real system does.

**What the rule should be.** Estimate the two thresholds from the full 15-day log, not from day 1. For each real start, check whether the agent's choice (Standard or Premium) is consistent with the rule for each candidate pair of thresholds. Keep the pair with the fewest disagreements, and then check the period-level tails above. Keep 1.64 only if the full-log check supports it. The collector should also rewrite the description to state the Premium condition, since `documents/user_prompt.md` gives only the 5-minute rule.

## What I checked

- **Counts unchanged.** Round 6 has 19,945 Premium and 29,027 Standard arrivals, 26 and 2,450 balks, and 48,960 starts, identical to rounds 3–5. With a work-conserving dispatch rule the queue length does not depend on which waiting caller is chosen, so these counts depend only on arrivals and service times, and the priority rule changes waits only.
- **Balks.** Unchanged; the per-period balk pattern still matches the real log (peaks in periods 3–5 and 10–12, none in periods 0–2 and 14–15).
- **Parameters.** The 16 per-period rates per class reproduce the real per-period call counts. Unchanged.
- **Round-3 and later fixes still in place.** Agents are freed on departure (`simulator.py:178`), and balk thresholds are 8 Premium and 5 Standard, counting waiting callers only (`:14`, `:188`).
- **Output format.** Four rows have an empty y1 or y3 because no Premium call came in that period; expected under the output convention.
- **Not verified.** I could not run the model, and I could not read all 4,858 real starts, so the rule is checked against day 1 only. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service fit cannot be reproduced from the folder.

VERDICT: PROBLEMS FOUND
