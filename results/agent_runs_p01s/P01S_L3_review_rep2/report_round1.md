# Validation report, round 1

## Problems found

### 1. Capacity is 8 customers in the system, not 7

- **Simulator (description, *Capacity and balking*):** an arrival balks when 7 customers are already in the system.
- **Real system:** arrivals are admitted with 0 to 7 customers in the system (162 admissions with exactly 7 present). Every one of the 114 balks happens with exactly 8 present. No balk occurs with 7 or fewer present.
  - Example, day 1, period 4: at 4.008732 customer 7 arrives with 7 in the system (customer 0 in Server 1, customer 1 in Server 2, customers 2–6 waiting) and is admitted. At 4.082836 customer 8 arrives with 8 in the system and balks.
- **Effect in round 1:** the round-1 log has 286 balks against 114 in the real data.
- **Rule:** at most **8** customers in the system. An arrival balks if 8 are in the system just before it (after departures at the same instant).

### 2. Server 2 starts when at least 3 customers are waiting, not 5

- **Simulator:** Server 2 starts only when it is idle and at least 5 customers are waiting.
- **Real system:** Server 2 starts with 3 waiting in 517 arrival-triggered starts, and with 3, 4, 5 or 6 waiting in 222, 153, 98 and 81 departure-triggered starts (1,071 Server 2 starts in total; the count includes the customer who has just joined when the start is triggered by an arrival).
  - At the end of every instant at which Server 2 is idle, the queue holds 0, 1 or 2 customers. It never holds 3 or more. So any moment with Server 2 idle and 3 waiting is followed at once by a start on Server 2.
  - Example, day 1, period 4, at 3.190693: customer 3 joins while customers 1 and 2 are waiting. Three customers are waiting, and Server 2 starts customer 1.
- **Effect in round 1:** the round-1 log has 621 Server 2 starts against 1,071 in the real data.
- **Rule:** Server 2 starts a customer whenever it is idle and at least **3** customers are waiting (checked when Server 2 becomes free and when an admitted arrival joins the queue). This is consistent with the data, which show no start in the other cases.

### 3. Server 2 takes the customer at the front of the queue, not the back

- **Simulator:** Server 2 takes the customer at the back of the queue, the one who joined most recently.
- **Real system:** all 1,071 Server 2 starts are the customer at the front of the queue, the one who has waited longest. No Server 2 start takes a customer from the back.
  - Example, day 1, period 4, at 3.190693: the queue is customers 1, 2, 3 (front first). Server 2 starts customer 1, and customer 3 stays in the queue.
  - Example, day 1, period 4, at 5.384900: Server 2 becomes free and starts customer 3, the front of the queue (queue 3, 4, 5, 6, 7).
- **Rule:** Server 2 takes the **front** of the queue (the same customer Server 1 would take).

### Combined evidence

I made a diagnostic copy of the round-1 simulator in `tmp/` with only these three changes (capacity 8, Server 2 threshold 3, Server 2 takes the front). Run on all 240 periods with the recorded state, arrivals and service times, it reproduces the real event log exactly: 0 event mismatches, 0 balk-count mismatches, and y1 and y2 identical to the history file (maximum difference 0).

The round-1 code as submitted fails the real data in 164 of 240 periods (event log, y1 and y2), and its balk count differs in 68 periods. Its maximum y1 error is 3.74 minutes. The builder's code follows the description faithfully, so these errors come from the description, not from the code.

## What I checked

- **Round-1 code against its own log:** running `submission/round1/sim/simulator.py` with the recorded inputs reproduces `model_log/round1.csv` exactly (240 periods, 0 mismatches). The log is a faithful output of the code.
- **Replay of the real event log against the rules:**
  - Server 1 always takes the front of the queue (3,400 starts, none from elsewhere), and is never idle while customers wait.
  - Server 2 starts are triggered only by arrivals (517) and by Server 2 departures (554). None is triggered by a Server 1 departure.
  - The log lists departures before starts and arrivals before starts at shared instants, and never an arrival and a departure at the same instant. So the processing order does not affect the occupancy counts.
- **Initial state and customer ids:** the replay of the real log, with the recorded initial states and ids −1, −2, … and −100/−101, is consistent (no departure of an unknown customer, no start on a busy server).
- **Split windows:** for all 240 periods, running from the recorded state at t = 15 with the remaining service values gives the same events as the full run from 15 to 30, for both the round-1 code and the diagnostic copy. Final queue and ids also match.
- **Arrival model (Poisson with rate per period):**
  - `fit.py` run on `data/` reproduces `params.json` exactly (16 rates, μ and σ).
  - Total arrivals (including balked) equal the number of `arrive` plus `balk` events (4,586).
  - Within periods 0, 4, 9 and 11, the gaps between arrivals agree with exponential distributions (KS p-values 0.65 to 0.98).
  - With `arrivals=None`, the simulated mean arrivals per period agree with the data: period 0 gives 8.00 vs 7.93, period 4 gives 32.74 vs 32.73, period 11 gives 34.20 vs 34.27.
- **Service model (lognormal, shared by both servers):**
  - μ = 0.30548 and σ = 0.55227 are the MLE values of `ln(s)` over the 4,471 `service` values, and match `params.json`.
  - KS test of the requirements against the lognormal: p = 0.27. Durations from the event log match the lognormal per server (Server 1 p = 0.78, Server 2 p = 0.20) and agree with each other (two-sample KS p = 0.43).
  - No difference between the first and second halves of the data (KS p = 0.55), and no trend by period.
- **Other description items:** the lognormal conditioning for customers in service at `t_start` and the fixed-service rule are as written, and the resumed-window test above passes.

VERDICT: PROBLEMS FOUND
