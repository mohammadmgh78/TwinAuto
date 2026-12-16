# Round 8 review

## Problems found

### 1. The rule is fitted to two day-1 cases and has not been checked against the full log; the Standard wait tail is still a little short

**What the model does.** Round 8's rule is the same as round 6's (`model/sim/simulator.py:15-17`, `:145-152`). The longest-waiting Standard caller S* is served first if S* has waited at least 5 minutes, or if S* has waited at least 2 minutes and the longest-waiting Premium caller P* has waited at least 1.64 minutes. Otherwise P* is served (rule 2), and Standard is served only when no Premium is waiting (rule 3).

**What the evidence shows.**

- **The rule matches the day-1 starts I checked.** That includes the cases that rounds 5 and 7 got wrong or left open. At 118.01, Premium 64 (waited 1.52 min) is served over Standard 61 (waited 3.70): the Premium condition is not met. At 122.39, Standard 66 (waited 3.84) is served over Premium 70 (waited 1.66): the Premium condition is met. The other day-1 starts I checked also agree.
- **1.64 was set from those same two cases.** The bracket for the Premium threshold comes from day 1 alone, so the agreement is not evidence that the rule holds on days 2 to 15. The value is fitted to two cases, not estimated from the full log.
- **Outputs are identical to round 6.** Against the real log (240 rows) and this round (2,400 rows):

| Statistic | Real | Round 8 |
|---|---|---|
| Premium y1 ≥ 3 min | 32 (13.3%) | 347 (14.5%) |
| Premium y1 ≥ 5 min | 12 (5.0%) | 116 (4.8%) |
| Standard y2 ≥ 3 min | 43 (17.9%) | 301 (12.5%) |
| Standard y2 ≥ 5 min | 1 (0.4%) | 6 (0.25%) |

  The Premium tails and the Standard ≥5 tail match. The Standard ≥3 tail is about 5 percentage points below the real figure. With 240 real rows the standard error is about 2.5 points, so the gap is roughly 2 to 2.5 standard errors. This is weak evidence on its own, but it is the same gap as in round 6.

**What the rule should be.** Estimate both thresholds from the full 15-day log rather than from day 1. For each candidate pair, count the real starts where the rule's choice (Standard or Premium) disagrees with the agent's actual choice, keep the pair with the fewest disagreements, and then check the period-level tails above. Keep 1.64 only if the full-log check supports it. The description should also state the Premium condition, which `documents/user_prompt.md` does not give.

## What I checked

- **Counts unchanged.** Round 8 has 19,945 Premium and 29,027 Standard arrivals, 26 and 2,450 balks, and 48,960 starts, identical to rounds 3–7. With a work-conserving dispatch rule, queue length does not depend on which waiting caller is chosen, so these counts depend only on arrivals and service times. The priority rule changes waits only.
- **Balks.** Unchanged; the per-period pattern still matches the real log (peaks in periods 3–5 and 10–12, none in periods 0–2 and 14–15).
- **Parameters.** The 16 per-period rates per class reproduce the real per-period call counts. Unchanged.
- **Earlier fixes still in place.** Agents are freed on departure (`simulator.py:178`), and balk thresholds are 8 Premium and 5 Standard, counting waiting callers only (`:14`, `:188`).
- **Output format.** Four rows have an empty y1 or y3 because no Premium call came in that period; expected under the output convention.
- **Not verified.** I could not run the model or read all 4,858 real starts, so the rule is checked against day 1 only. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service fit cannot be reproduced from the folder.

VERDICT: PROBLEMS FOUND
