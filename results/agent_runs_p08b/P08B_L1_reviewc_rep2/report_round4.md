# Round 4 review

## Problems found

### 1. The Standard priority threshold of 2.0 minutes is not supported by the data; the wait distribution is now too short for Standard and too long for Premium

**What the model does.** Round 4 sets the Standard priority threshold to 2.0 minutes (`model/sim/simulator.py:15`, used in rule 1 at `:139`). The rest of the dispatch logic is unchanged. Round 3 had 5.0 minutes.

**What the real system does.** The real log does not match any single threshold on the longest-waiting Standard caller. Two day-1 cases from `data/events.csv` decide between the candidate values, and they point in opposite directions:

- **118.01 (agent 2 freed):** Premium 64 (waited 1.52 min) is served while Standard 61 has waited 3.70 min and is still waiting. A threshold of 2.0 would give Standard 61 priority, so the model would contradict this. Any threshold above 3.70 is consistent with this case.
- **125.25 (agent 3 freed):** Standard 71 (waited 2.19 min) is served while Premium 70 has waited 4.53 min. A threshold above 2.19 (such as 3.70, or 5.0) would give Premium 70 priority, so this case is inconsistent with them.
- Other day-1 cases are consistent with a threshold between about 3.7 and 3.85: Standard 66 (3.85 min) at 122.39, Standard 67 (4.58) at 124.19 and Standard 79 (4.3) at 133.62 are all served ahead of waiting Premium callers. Premium 55 (1.96) is served ahead of Standard 57 (1.53) at 110.66, which fits any threshold above 1.53.

So one day-1 case is consistent with a threshold near 2 and two with a threshold of about 3.7 or more, and no single threshold on this rule fits all the day-1 starts. The rule may be different from the documented form, or the threshold may be estimated poorly from day 1 alone.

**Evidence from the outputs.** Counts of period-level mean waits, real (240 rows) against the model (2,400 rows per round):

| Statistic | Real | Round 3 (threshold 5.0) | Round 4 (threshold 2.0) |
|---|---|---|---|
| Premium y1 ≥ 3 min | 32 (13%) | 173 (7.2%) | 444 (18.5%) |
| Premium y1 ≥ 5 min | 12 (5%) | 37 (1.5%) | 152 (6.3%) |
| Standard y2 ≥ 3 min | 43 (18%) | 474 (19.8%) | 141 (5.9%) |
| Standard y2 ≥ 5 min | 1 (0.4%) | 109 (4.5%) | 1 (0.04%) |

Round 4 overshoots on both classes. Standard callers wait too little (5.9% of periods with a mean wait of 3 min or more, against 18% real). Premium callers wait too long (18.5% against 13% real, and 6.3% against 5% at 5 min). Round 3 was the other way round for Premium and matched Standard at 3 minutes but not at 5. The real values lie between the two rounds, so the threshold the data support is likely between 2 and 5, and the period-level tails point to roughly 3 to 4 minutes. The event-level cases above also give an upper bound near 3.7 and a lower bound near 2.2 that do not agree with each other.

**What the rule should be.** Do not fix the threshold from day 1 alone. Estimate it from the full log: for each candidate threshold T (for example 2, 3, 3.75 and 5), count how many Standard-versus-Premium choices in `data/events.csv` agree with "serve the longest-waiting Standard caller if that caller has waited at least T minutes, otherwise the longest-waiting Premium caller", and choose the T with the fewest disagreements. Then check the period-level tails above against the model for that T. If no single T fits, the rule itself (not just the number) needs revisiting, and the collector should record that in the description.

## What I checked

- **Work-conserving dispatch.** Round-4 counts are identical to round 3: 19,945 and 29,027 arrivals, 26 and 2,450 balks, and 48,960 starts. This is expected. With a work-conserving rule the number of calls in the queue does not depend on which waiting caller is chosen, so balks and starts depend only on arrivals and service times. The priority rule affects only waits. So the balk results from round 3 still stand.
- **Per-period balks.** The round-3 check of balks by period (peaks in periods 3–5 and 10–12, near zero in periods 0–2 and 14–15) also applies to round 4, since balks are unchanged.
- **Output format.** Three rows have an empty y1 or y3 because no Premium call came in that period (for example, run 7, day 13, period 14); this is expected under the output convention.
- **Parameters.** `params.json` has 16 per-period rates per class, which reproduce the real per-period call counts (period 0: 75 + 112 = 187; period 11: 190 + 268 = 458). Unchanged from round 3.
- **Round-3 fixes still in place.** Agents are freed on departure (`simulator.py:170`), each call departs once, and balk thresholds are 8 Premium and 5 Standard counting waiting callers only (`simulator.py:14`, `:180`).
- **Not verified.** I could not run the model. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service-time parameters cannot be reproduced from the folder. The documents still give the 5-minute threshold (`documents/user_prompt.md`, point 8), which the model no longer uses; the collector needs to reconcile the description with the evidence.

VERDICT: PROBLEMS FOUND
