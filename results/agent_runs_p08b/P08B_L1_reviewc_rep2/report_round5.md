# Round 5 review

## Problems found

### 1. The rule's Premium condition (waited at least 2 minutes) contradicts a real start at 122.39; the rule is also not in the documents

**What the model does.** Round 5 changes dispatch rule 1 to a two-part test (`model/sim/simulator.py:15-16`, `:137-148`). The longest-waiting Standard caller S* is served first if either:
- S* has waited at least 5 minutes on its own (`_STANDARD_PATIENCE_ALONE = 5.0`), or
- S* has waited at least 2 minutes **and** the longest-waiting Premium caller P* has also waited at least 2 minutes (`_STANDARD_PATIENCE = 2.0`).

Otherwise rule 2 gives the longest-waiting Premium caller priority, and rule 3 gives Standard when no Premium is waiting.

**What the real system does.** At 122.39 (day 1 of `data/events.csv`), agent 1 is freed. The waiting callers are Standard 66 (arrived 118.54, waited 3.84 min), Standard 67 (waited 2.78), Standard 69 (waited 1.9) and Premium 70 (arrived 120.72, waited 1.66 min). The real system serves Standard 66. Under round 5, Premium 70 has waited less than 2 minutes, so the second condition fails and rule 2 serves Premium 70. The model would make this start differently from the real system.

The other day-1 cases I checked agree with round 5. Standard 61 at 119.93 (waited 5.6, over 5 minutes) and Standard 62 and 63 at 121.07 and 122.24 (waited 5.9 and 5.9) are served by the 5-minute condition. Premium 64 at 118.01 is served while Standard 61 (waited 3.70) is waiting, which is consistent with Premium 64 having waited only 1.52 minutes. Standard 71 at 125.25, Standard 69 at 124.37, Standard 72 at 127.19, Standard 74 at 129.25, Standard 79 at 133.62 and Standard 89 at 140.50 are all served with both waits at or above 2 minutes. Premium 55 at 110.66 is served over Standard 57 (waited 1.53).

**What the cases suggest.** The two day-1 cases that bear on the Premium condition are 118.01 and 122.39. At 118.01 the real system served Premium 64 (waited 1.52 min) while Standard 61 had waited 3.70 min, so the Standard caller was not given priority. At 122.39 the real system served Standard 66 (waited 3.84 min) while Premium 70 had waited 1.66 min, so the Standard caller was given priority. Together they fit a Premium threshold between about 1.52 and 1.66 minutes, with the Standard threshold near 2 minutes. That is a candidate, not an estimate: it comes from two cases on one day.

**Evidence from the outputs.** Round-5 period-level tails (2,400 rows) against the real log (240 rows):

| Statistic | Real | Round 5 |
|---|---|---|
| Premium y1 ≥ 3 min | 32 (13%) | 325 (13.5%) |
| Premium y1 ≥ 5 min | 12 (5%) | 108 (4.5%) |
| Standard y2 ≥ 3 min | 43 (18%) | 333 (13.9%) |
| Standard y2 ≥ 5 min | 1 (0.4%) | 9 (0.4%) |

These match closely, better than rounds 3 and 4. The Standard ≥3 rate is 4 percentage points below the real figure. With 240 real rows the standard error on 18% is about 2.5 percentage points, so the gap is within sampling error. The tails are not, on their own, enough to fix the Premium condition.

**What the rule should be.** Replace the two fixed thresholds with values estimated from the full 15-day log, and state the rule in the description. The description must include the Premium condition, which the documents do not give. Concretely:
- For each start, record the longest-waiting Standard and Premium callers and whether the real agent picked Standard or Premium.
- Test the candidate pairs (Standard threshold near 2 minutes, Premium threshold between about 1.5 and 2 minutes) and any others suggested by the full check, and keep the pair with the fewest disagreements with the real starts.
- Keep the 5-minute solo condition only if the full check supports it.

## What I checked

- **Counts unchanged.** Round 5 has 19,945 Premium and 29,027 Standard arrivals, 26 and 2,450 balks, and 48,960 starts, the same as rounds 3 and 4. With a work-conserving dispatch rule the queue length does not depend on which waiting caller is chosen, so these counts depend only on arrivals and service times. The priority rule changes waits only.
- **Balks.** Unchanged from round 3; the per-period balk pattern still matches the real log (peaks in periods 3–5 and 10–12).
- **Parameters.** 16 per-period rates per class reproduce the real per-period call counts. Unchanged.
- **Round-3 and round-4 fixes still in place.** Agents are freed on departure (`simulator.py:177`), and balk thresholds are 8 Premium and 5 Standard counting waiting callers only (`:14`, `:187`).
- **Output format.** Four rows have an empty y1 or y3 because no Premium call came in that period; expected under the output convention.
- **Not verified.** I could not run the model. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service fit cannot be reproduced from the folder. The documents still say the Standard threshold is 5 minutes with no Premium condition (`documents/user_prompt.md`, points 8–10); the collector needs to rewrite the rule to match the model, or the evidence, before the next round.

VERDICT: PROBLEMS FOUND
