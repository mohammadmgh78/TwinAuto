# Review of round 1

## Problems found

### 1. Completed jobs go back into the queue and are served again (simulator.py:175)

- **What the model does:** when a repair finishes, `simulate_period` records a `depart` event but then appends the job back onto `shop.queue` (`queue.append({"id": b["id"], ...})`). The job is therefore never removed from the shop. It is dispatched again, a new `start` is recorded for the same id, and a new service time is drawn for it. Repeated repairs of the same job continue until the end of the window.
- **What the real system does:** each job departs once and leaves. In `data/events.csv`, for example, job 1 starts on server 2 at 0.84 and departs at 5.65 with no later `start` for id 1. Job 2 departs at 18.85 and is not started again.
- **Evidence:**
  - `model_results/round1/events.csv`, run 1, day 1: `depart,1,1` at t = 9.126686 is followed at the same instant by `start,1,1` on server 1. The same happens at 15.719868 (job 1, server 1) and 21.480966 (job 3, server 3). Job 1 is therefore "served" at least three times in one day.
  - Counts over all 10 runs x 15 days: `arrive` 12,558 (about 83.7 per day, which matches the real 1,254 arrivals in 15 days, about 83.6 per day, and the fitted rates). `start` 34,787 and `depart` 34,337. Every departure is followed by a new start, so the starts exceed the departures by exactly 450 = 3 x 150 days. That is the number of jobs in service at the end of each day, so all three technicians are still busy at the end of every simulated day. In the real data, the job count is not inflated this way.
  - Consequence in the outputs: run 1, day 1 has y1 = 34.3 min in period 1, 105.1 min in period 5 and 408.2 min in period 15. Its y4 rises to 35.8 in period 5 and 100.7 in period 15. The real day 1 has y1 = 20.8 and y4 = 3.7 in period 5, and y4 = 0.0 in period 15. The model's waits and queue keep rising through the day, while the real shop's queue is small in the periods I looked at (for example, real day 1 periods 8 and 15 have y4 = 0).
- **What the rule should be:** when a repair finishes, the job leaves the system. Record the `depart` event and do not append the job to `queue`. The job must not be dispatched again. When the state is carried from one period to the next, only the jobs still in the queue or still in service should be carried. A job that has departed must not be carried.

### 2. The fitting code reads a file that is not in the data folder (model/sim/fit.py:23)

- **What the code does:** `fit()` reads `data_dir/history.jsonl` (one JSON row per day, with `period`, `arrivals` and `starts` lists). It is run with `data/` as the default.
- **What is in the folder:** `data/` contains only `events.csv` and `outputs.csv`. There is no `history.jsonl`, so `fit.py` cannot be run on the data as delivered, and I cannot confirm where `params.json` came from.
- **Evidence:** file listing of `reviewer/data/` (only `events.csv` and `outputs.csv`). The arrival rates in `params.json` agree with the event log for the four periods I counted (see below), so the parameters appear to come from the same data, but I cannot confirm that from the code.
- **What the rule should be:** `fit.py` should read the event log that is actually supplied (`data/events.csv`). The arrival rate for period p is the number of `arrive` events with time in [30p, 30p+30), divided by (15 days x 30 min). The service time of a job is its `depart` time minus its `start` time (same id and server). The lognormal mu and sigma of type k are the mean and standard deviation of the logs of those service times for all jobs of type k.

## What I checked

- **Dispatch logic (simulator.py:67-88):** the candidate filter `CAN` matches the spec (Technician 1 does A and C, Technician 2 does B and C, Technician 3 does all). Type C is preferred, then the longest-waiting job by (arrival time, id). Free technicians are offered work in the order 1, 2, 3. The code matches the rule in `documents/user_prompt.md`. I checked this by reading the code. I did not run it.
- **Arrival process (simulator.py:135-142):** exponential inter-arrival times with one rate per period, and types drawn uniformly over A, B and C. This matches `user_prompt.md`.
- **Arrival rates:** I counted real arrivals in four periods. Periods 0, 4, 11 and 15 have 51, 103, 129 and 41 arrivals over 15 days. These equal rate x 450 for the rates in `params.json` (0.1133, 0.2289, 0.2867, 0.0911), so the fitted rates match. The model's round-1 arrivals average 83.7 per day against the real 83.6, which is also consistent.
- **Service-time family:** lognormal per type, the same for all technicians (simulator.py:57-65, params.json). This matches `user_prompt.md`. The fitted values of mu and sigma were not checked numerically against the real repairs. Doing that by reading 1,236 start/depart pairs was not practical.
- **No breaks:** the simulator has no break logic, which matches "technicians work continuously". I did not find any real-data evidence against this.
- **No limit on the queue:** the queue is an unbounded list. This matches the spec.
- **Output definitions (simulator.py:189-200):** y1, y2 and y3 are computed over jobs that start in the window, and y4 is the time-average queue length. These match `data/outputs.csv` and the definitions in `CLAUDE.md`.
- **Not checked:** the harness that runs the simulator over 15 days and resets state at the start of each day (it is not in `model/sim/`). The per-type service means and sigmas in `params.json` against the real repairs. Real-data rules I did not test exhaustively, such as "no job waits while a technician who can serve it is idle".

VERDICT: PROBLEMS FOUND
