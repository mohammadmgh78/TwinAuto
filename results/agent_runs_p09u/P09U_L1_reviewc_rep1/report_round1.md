# Review of round 1

## Problems found

### 1. Waiting time is measured from the last service start, not from the arrival (model logic)

- **What the model does:** in `model/sim/simulator.py`, `start()` (lines 134–137) sets `w['q'] = t` for every caller still in the queue each time any caller starts service. A caller's recorded wait is therefore `start time − time of the most recent service start`, not `start time − arrival time`. Every wait that spans another service start is understated, which biases y1 (mean wait) and y3 (share waiting more than 2 min) low.
- **What the real system does:** a caller waits from arrival to start of service. The real log is consistent with this (e.g. day 1, caller 53 arrives 116.31 and starts 121.03; the queue is FCFS by arrival).
- **Evidence (model_results/round1/events.csv, run 1, day 1):**
  - Caller 4 arrives at 3.486505 and starts at 4.364498, so its true wait is 0.878 min. The code measures from caller 3's start at 3.851675, so it records 0.513 min.
  - Caller 9 arrives at 11.303664 and starts at 11.849275, so its true wait is 0.546 min. The code measures from caller 8's start at 11.643944, so it records 0.205 min.
  - The event log itself shows these arrival and start times; the recorded waits are derived from the code, not from an output file.
- **What the rule should be:** a waiting caller's wait = its start-of-service time − its arrival time. Its queue time is set once, at arrival, and never changed. In the code, delete the loop in `start()` that sets `w['q'] = t` for the remaining queue.

### 2. Agent 3 takes calls directly on arrival, and does not always go to the back office at once (contradicts the documents)

- **What the model does:** Agent 3 starts a call only when 4 or more callers are waiting (`dispatch`, line 155), or immediately after finishing a call if someone is waiting (`depart`, lines 170–172). When nobody is waiting, Agent 3 leaves the phones at once. A caller arriving to an empty queue is therefore never answered by Agent 3.
- **What the real system does:** Agent 3 sometimes answers a caller who arrives while Agents 1 and 2 are busy and nobody is waiting, including shortly after Agent 3 finished its previous call.
- **Evidence (data/events.csv, day 1; a start on server 3 on the same time as that caller's arrival):**
  - Caller 57 arrives and starts on Agent 3 at 123.93, 0.09 min after Agent 3 finished caller 53 (lines 167–169). The queue is empty and Agents 1 and 2 are busy.
  - Caller 62 arrives and starts on Agent 3 at 128.41, 0.36 min after Agent 3 finished caller 57 at 128.05. The queue is empty; Agent 1 is on caller 60 and Agent 2 on caller 61 (lines 182–184).
  - Other day-1 cases of the same kind (arrival time = start time, Agent 3, queue empty): callers 127 (251.70), 132 (262.87), 140 (276.32), 149 (292.38), 155 (303.88) and 164 (314.35).
  - Of the first 30 starts on Agent 3 in day 1 (up to 366 min), 8 were of this kind. Across the whole log, 152 Agent 3 starts directly follow an arrival line; this is an upper bound, as it includes queued starts too.
  - Counter-example: at 236.17 caller 120 arrives while Agents 1 and 2 are busy and Agent 3 has been idle since 215.74 (its last call, caller 113). Caller 120 waits 1.2 min for Agent 2 (lines 340–359). So Agent 3 does not take every arrival when idle.
- **Model vs real:** the model cannot produce a zero-wait Agent 3 start on arrival. Its rate of Agent 3 starts matches the real log in aggregate (about 504 per run against 496 in the real data, or 12.8% against 12.6% of starts), so the aggregate share does not validate the rule.
- **What the rule should be:** not yet determined. The collector should establish when Agent 3 is available to take an arriving call with an empty queue. Four observed cases with a 0.1–9 min gap since Agent 3's last call ended were taken, and one case with a 20 min gap was not; that is a hypothesis to test, not an established rule. Until it is, the description should not state "back office at once" as the rule.

### 3. The arrival rate varies through the day (contradicts "one constant rate")

- **What the model does:** `simulator.py` lines 102–109 generate arrivals with one exponential rate for the whole day (`params.json`: 0.5479 calls per minute).
- **What the real system does:** the arrival rate is not constant. Arrivals in 60-minute blocks over 15 days (data/events.csv, `arrive` events):

  | Minutes | 0–60 | 60–120 | 120–180 | 180–240 | 240–300 | 300–360 | 360–420 | 420–480 |
  |---|---|---|---|---|---|---|---|---|
  | Arrivals | 344 | 595 | 572 | 412 | 398 | 713 | 577 | 334 |

  Expected with one constant rate: about 493 per block. Chi-square ≈ 274 on 7 df, which is far beyond any reasonable threshold. The peak in 300–360 min and the lows at 0–60 and 420–480 min are both large.
- **What the rule should be:** a Poisson process whose rate changes by half-hour period: 16 rates, one per period, each estimated as (arrivals in that period over the 15 days) ÷ (15 × 30 minutes). The arrival generator must use the period rate in force at each time. I checked only 60-minute resolution; finer resolution was not checked.

## What I checked

- **Dispatch order and threshold:** Agents are offered callers in the order 1, 2, 3 (`dispatch`, lines 149–157), and Agent 3 is started only when 4 or more are waiting (line 155). Verified in the model log: at 77.66 (run 1, day 1) caller 40 starts on Agent 3 when callers 40–43 are waiting (4 in queue).
- **Agent 3 after finishing:** after a call on Agent 3 with someone waiting, Agent 3 takes the head of the queue (lines 170–172). Consistent with the document; verified in real data at 136.78 (callers 67 and 68 waiting; caller 67 taken).
- **FCFS, non-preemptive service, no hang-ups:** queue is a FIFO deque; service runs to completion (`depart` events are scheduled at start + service time). Consistent with the document.
- **Service family:** lognormal, one distribution for all agents (`draw_service`, line 121; `params.json` `service_family` = lognormal). The rule matches the document. The parameters themselves were not checked (see below).
- **Event ordering:** departures are processed before arrivals at the same time (`_RANK_DEPART` < `_RANK_ARRIVE`), and queue-length area for y4 is advanced before each event (`advance`, lines 126–130). Both are correct.
- **Output definitions:** y1 (mean wait of callers starting in the period), y2 (share by Agent 3), y3 (share waiting more than 2 min, `WAIT_THRESHOLD` = 2.0) and y4 (time-average queue) match the definitions in CLAUDE.md, apart from the wait bug in problem 1.
- **Volumes:** real log has 3,945 arrivals and 3,944 starts. Model round 1 averages 3,956 arrivals and 3,943 starts per run (10 runs × 15 days). The arrival rate fitted in `params.json` (3,945 ÷ 7,200 min = 0.5479) matches the real count.
- **Day start:** each day starts empty (model events, run 1, day 1, first arrival at 0.94 min).
- **Not checked:**
  - `fit.py` reads `data/history.jsonl`, which is not in `data/`. I could not re-derive `params.json` from the data here. The service parameters (mu = 1.0580, sigma = 0.5273) are therefore unverified.
  - `params.json` reports 3,944 service times, which equals the number of starts. The real log has 3,927 departs; the 17 calls still in service at 480 min have no depart event. How those 17 entered the service sample is unknown.
  - The per-period y1–y4 values in round 1 were not compared with the real per-period values beyond the spot checks above, so the size of the bias from problem 1 is not measured.

VERDICT: PROBLEMS FOUND
