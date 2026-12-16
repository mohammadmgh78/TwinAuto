# Review of round 1 model

Scope: `model_results/round1/` (10 runs × 15 days) against `data/` (real days 1–15). Checked against the logic and inputs in `documents/user_prompt.md`, and against what the real event log shows. Where they differ, the real data decide.

## Problems found

### 1. Agent 3 goes back to the back office at once; in reality it stays on the phones for about 10 minutes

- **Model:** when Agent 3 finishes a call and nobody is waiting, it leaves for the back office immediately. A caller who arrives later to an empty queue, with Agents 1 and 2 busy, waits. In 150 simulated days there are 137 such arrivals and none is taken by Agent 3.
- **Real system:** Agent 3 keeps taking calls for a while after its last call ends with nobody waiting. 133 real arrivals found the queue empty with Agents 1 and 2 busy and were answered straight away by Agent 3. Each came between 0.03 and 9.72 minutes after Agent 3's previous call ended with nobody waiting (median 3.2 min). In the 11 cases where the first such arrival came 11.0–34.8 minutes after Agent 3's last call ended, Agent 3 did not take it. So the data put the end of the idle window between 9.7 and 11.0 minutes.
- **Example:** day 1. Agent 3 finished customer 106 at 211.16 min with nobody waiting. Customer 112 arrived at 213.04 min (1.9 min later) to an empty queue, with Agents 1 and 2 busy, and Agent 3 started it at once.
- **Rule:** when Agent 3 finishes with nobody waiting, it stays on the phones. If a caller arrives while it is idle on the phones, Agent 3 takes that caller at once, as for any free phone agent. Agent 3 returns to the back office when it has been idle on the phones for about 10 minutes (the data bound this between 9.7 and 11.0 minutes; 10 fits). The join rule itself is correct (see below).

### 2. Agent 3's service times are about twice those of Agents 1 and 2

- **Model:** all three agents draw service from one lognormal with the same parameters. Agent 3 averages 3.42 min, the same as Agents 1 and 2.
- **Real system:** Agent 3 is much slower. Log-scale mean 1.69 versus 0.99 for Agents 1 and 2, with the same spread (sd of log about 0.48). Mean service: Agent 3 6.09 min (510 calls); Agent 1 3.03 min (1819 calls); Agent 2 3.02 min (1542 calls). The gap is the same in every part of the day (Agent 3 log-mean 1.68–1.72 in each of the four period bands) and for both arrival-triggered and queue-triggered calls.
- **Rule:** Agents 1 and 2 use lognormal with log-mean 0.99 and log-sd 0.49 (mean about 3.0 min). Agent 3 uses lognormal with log-mean 1.69 and log-sd 0.48 (mean about 6.1 min). This contradicts the "same distribution for all agents" in `documents/user_prompt.md`; the data follow, as the decision maker's note allows.

### 3. Agents 1 and 2 are also served too slowly

- **Model:** log-mean 1.08 and log-sd 0.54 (mean 3.42 min), for all agents.
- **Real system:** log-mean 0.99 and log-sd 0.49 for Agents 1 and 2 (mean 3.03 min). A lognormal fits the real data well (KS p-values 0.71 and 0.81), and the model's shape also fits (KS p 0.78–0.90). The difference is in the parameters: the model's mean service is about 13% too long (n = 17,002 and 15,429 model calls versus 1,819 and 1,542 real calls; the standard error of the mean is far below the 0.39-min gap).
- **Rule:** use the Agent 1/2 parameters in Problem 2 for Agents 1 and 2. Do not use a common distribution.

### Effect on the outputs

Averages over all periods and days, real versus model:

| Output | Real | Model |
|---|---|---|
| y1 mean wait (min) | 1.73 | 1.94 |
| y2 Agent 3 share | 0.108 | 0.132 |
| y3 share waiting over 2 min | 0.294 | 0.377 |
| y4 time-average queue | 1.20 | 1.27 |

The model waits longer in most periods (for example period 5: 3.04 vs 2.70; period 6: 2.30 vs 1.70; period 8: 1.12 vs 0.79), and Agent 3 is on the phones more often. Problems 1–3 explain these differences.

As a check on the rules above, I ran a scratch simulation (not part of the model) that uses the real per-period arrival rates, the lognormal parameters in Problems 2 and 3, and a 10-minute Agent 3 idle window. Averaged over 300 simulated days it gives y1 1.63, y2 0.109, y3 0.281, y4 1.10, against real values of 1.73, 0.108, 0.294, 1.20. So the corrected rules reproduce the overall outputs closely. Some single periods still differ (for example period 12: real 4.02 vs simulated 2.76, and periods 11–13 generally run higher in the real data). With 15 real days that may be noise, and I have not established a rule for it.

## What I checked

- **Arrivals:** real and model arrival counts per 30-minute period match closely across all 16 periods (for example period 4: 21.4 real vs 21.3 model per day; period 12: 21.5 vs 21.6). Dispersion across days is about 1, consistent with Poisson per period. No problem found.
- **Output definitions:** recomputing y1–y4 from the real event log reproduces `data/outputs.csv` exactly (y1 and y4 to 1e-6), so the definitions are confirmed: y1–y3 are by start period, y4 is the time-average number waiting.
- **First come, first served:** every start takes the longest-waiting caller, in both the real and model logs. No violations.
- **Lowest-numbered free phone agent:** when Agent 1 or Agent 2 is free, the call goes to the lower-numbered free agent. No violations in either log.
- **No double booking, and departs by the right agent:** no violations in either log.
- **Agent 3 join rule:** the model's arrival-triggered joins all happen when exactly 4 callers are waiting including the arrival, and leave 3 waiting. The real data's 44 joins of this kind also match (queue of 4 including the arrival, three remain). No problem found with the threshold of 4.
- **Agents 1 and 2 take calls before Agent 3 when both are free:** checked in both logs; no violations.
- **Service shape:** lognormal fits well for each agent in both logs (KS checks above). Service time does not change across the day in the real data.
- **Callers do not leave:** the only real arrivals without a start event (3 of 3,888) arrived in the last 0.5 minutes of their day (479.5–479.8 min), so they are end-of-day truncation. No hang-ups are needed to explain the data.

VERDICT: PROBLEMS FOUND
