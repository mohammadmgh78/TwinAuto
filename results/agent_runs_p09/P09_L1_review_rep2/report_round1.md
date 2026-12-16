# Review of round 1 model

Scope: real help desk data (15 days, 3,885 calls started) against the round-1 model (10 runs × 15 days, 38,918 calls started). Times are in minutes. "Period p" is minutes 30p to 30p+30.

## Problems found

### 1. Agent 3 does not go back to the back office at once after a call; it stays available for about 10 minutes

- **What the model does:** after finishing a call with nobody waiting, Agent 3 goes back to the back office at once. It then takes a call only when a call arrival leaves 4 or more callers waiting (Agent 3 started 1,170 calls this way over the 10 runs; every one was at queue length 4 after arrival, and none at shorter queues).
- **What the real system does:** after Agent 3 finishes a call with nobody waiting, it stays available for about 10 minutes. During that time, a call that arrives while Agents 1 and 2 are both busy and nobody is waiting goes to Agent 3 at once.
  - Real arrivals that find Agents 1 and 2 busy, nobody waiting, and Agent 3 with a known return time: 350.
  - Within 9.7 minutes of Agent 3's return: 133 of 133 went to Agent 3 (largest such gap 9.72 min).
  - From 10 minutes onward: 0 of 217 went to Agent 3.
  - Example: day 1, Agent 3 finishes call 106 at 211.16 min with nobody waiting. At 213.04 min, call 112 arrives while Agents 1 and 2 are busy with nobody waiting, and starts with Agent 3 at once. Again at 221.44 min (call 117, 2.8 min after Agent 3's next return at 218.68 min). See `data/events.csv`, day 1.
  - Real Agent 3 starts triggered by an arrival with queue length 1 after arrival: 133 (all the in-window cases). The model has none.
- **What the rule should be:** when Agent 3 finishes a call and nobody is waiting, it stays available on the phones. If a call arrives while Agents 1 and 2 are both busy and nobody is waiting, Agent 3 takes that call at once. If no call arrives within about 10 minutes, Agent 3 goes to the back office. Agent 3 still joins on a 4th waiting caller at arrival (the 44 real cases at queue length 4 all joined, which the model matches). Use a 10-minute window.
- **Effect on outputs:** the missing help at light load is consistent with the model's waits being too long in quiet periods (see problem 3). The model's queue also reaches 4 far more often than the real system: 117 threshold joins per 15 days per run in the model, against 44 in the real data. That is consistent with the real 10-minute help preventing queues from building.

### 2. Agent 3's calls are about twice as long as Agents 1 and 2's; the model gives all agents the same distribution

- **What the model does:** one lognormal service distribution for all agents, fitted to the pooled data (log-mean 1.083, log-sd 0.540). Mean service about 3.41 for each agent (Agent 3 included).
- **What the real system does:** Agents 1 and 2 have the same distribution, and Agent 3 has the same spread but a higher location:

  | Agent | n | Mean (min) | Median (min) | Log-mean | Log-sd |
  |---|---|---|---|---|---|
  | 1 | 1,819 | 3.03 | 2.66 | 0.992 | 0.486 |
  | 2 | 1,542 | 3.02 | 2.73 | 0.989 | 0.487 |
  | 3 | 510 | 6.09 | 5.42 | 1.690 | 0.481 |

  The difference in log-mean between Agent 3 and Agents 1/2 is about 0.70 (≈ ln 2), with a Welch t of 30.6 on log service times. The result does not depend on how Agent 3 got the call (arrival-triggered mean log-service 1.715; continuing a call 1.677).
- **What the rule should be:** Agents 1 and 2: lognormal with log-mean about 0.99 and log-sd about 0.49. Agent 3: lognormal with log-mean about 1.69 and log-sd about 0.48 (mean about 6.1 min). This contradicts the decision maker's description (`user_prompt.md`) that service times are the same for all agents.
- **Effect on outputs:** the real system's peak-time waits (periods 12–13) are higher than the model's, which is consistent with Agent 3's longer calls. The model's pooled fit also gives Agents 1 and 2 calls about 12% longer on average than the data (mean 3.41 vs 3.03), because the pooled location and spread are fitted to the mixture.

### 3. Output mismatch (symptom of problems 1 and 2)

Per-period means over days (real | model):

| Period | y1 wait (min) | y3 share waiting > 2 min | y4 mean queue |
|---|---|---|---|
| 0 | 0.21 \| 0.34 | 0.04 \| 0.07 | 0.08 \| 0.13 |
| 7 | 0.67 \| 1.10 | 0.16 \| 0.22 | 0.29 \| 0.48 |
| 12 | 4.02 \| 3.22 | 0.61 \| 0.60 | 3.21 \| 2.41 |
| 13 | 3.54 \| 2.40 | 0.46 \| 0.45 | 2.22 \| 1.47 |
| 15 | 0.35 \| 0.89 | 0.06 \| 0.18 | 0.15 \| 0.35 |

Overall (day-period average): y1 1.73 real vs 1.91 model; y3 0.29 vs 0.37; y4 1.20 vs 1.25; share of calls started by Agent 3 13.2% (511/3,885) vs 16.3% (6,327/38,918).

The model waits too long in quiet periods, where the real system's Agent 3 is available for the 10-minute window, and too little at the 12–13 peak, where Agent 3's longer calls matter. These are the pattern the two problems above would produce; I have not run a model to confirm the attribution.

## What I checked

- **Arrival rates:** real calls per period over 15 days match the model's per-period means and variances (e.g. period 4: 21.4 vs 22.5; period 12: 21.5 vs 21.1; total 259.2 vs 259.7 per day). Counts per period are close to Poisson (variance/mean near 1). **Correct.**
- **Output definitions:** I recomputed y1–y4 from the event logs for both the real data and the model. My recomputed values match `data/outputs.csv` and `model_results/round1/outputs.csv` to within 1e-6. The comparison above uses these matching definitions.
- **Queue order (FIFO):** every start in both logs is the longest-waiting caller. **Correct.**
- **Lowest-numbered free agent:** whenever a call starts on Agent 2, Agent 1 is busy; Agent 3 starts only when Agents 1 and 2 are both busy (real and model). **Correct.**
- **Taking the next caller at once:** when Agents 1, 2 or 3 finish with callers waiting, the same agent starts the next caller at the same timestamp (real: 1,012 / 922 / 334; model: 10,808 / 10,516 / 5,157). **Correct.**
- **Agent 3 joins on the 4th waiting caller:** all 44 real joins at queue length 4 after arrival, and no model joins at other queue lengths. **Correct** (but see problem 1 for the other real joins).
- **Agent 3 keeps taking calls while callers wait:** real and model both show Agent 3 continuing after its own call whenever callers are waiting. **Correct.**
- **Service-time family:** agents 1 and 2 are lognormal by a normality check on the log times (KS p ≈ 0.86); Agent 3 likewise (p ≈ 0.78). The family is right; the parameters differ by agent (problem 2).

VERDICT: PROBLEMS FOUND
