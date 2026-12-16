# Review of round 1

## Problems found

### 1. Completed repairs are put back in the queue, so every job is repaired again and again

- **What the model does.** In `model/sim/simulator.py`, when a repair finishes (`kind[0] == "c"`, lines 171–177), the code sets the server free and then appends the finished job to `shop.queue` (line 175), with a new queue-entry time `q = t`. The job never leaves the shop. `dispatch` then starts it again, usually on the same technician, and logs a new `start` for the same id. The departing job is also carried over to the next period through `state["queue"]` (line 218).
- **What the real system does.** Each job is repaired once: one `arrive`, one `start`, one `depart`. Example from `data/events.csv`, day 1: job 2 (type C) arrives at 12.93 min, starts with Technician 1 at 12.93, and departs at 18.85. It is never started again.
- **Evidence from `model_results/round1/events.csv`.**
  - Run 1, day 1, job 1 (type A) starts with server 1 at 4.55 and departs at 9.13. The next row is `start, id 1, server 1` at 9.13. The same job is repaired again straight after it finished.
  - Run 1, day 1 has 106 arrivals but 244 `start` events. The real system has 1 start per job (1254 arrivals and 1254 starts over 15 days).
  - Over all 10 runs × 15 days the model has 12,558 arrivals and 34,337 `depart` events, about 2.7 departures per job. The real data has exactly 1 per job.
  - The queue never drains. In run 1, day 1, the mean wait (y1) rises through the day from 5.9 min (period 0) to 408.2 min (period 15), with y3 = 1.0 in most periods and the number waiting (y4) reaching 100.7. In the real data, day 1 y1 is 0 to 20.8 min, y3 is at most 0.6, and y4 is at most 3.9.
  - The same growth appears in every run and day. For example, run 1 day 2 y1 reaches 420.4 at period 15, and run 1 day 3 reaches 396.0 at period 14.
- **What the rule should be.** When a repair finishes, the job leaves the shop. Record its `depart` event and do not add it to the queue or to `state["queue"]`. Only jobs that have arrived and not yet started should be in the queue. Re-run the model and check that the number of `start` events per run-day equals the number of arrivals, as it does in the real data.

### 2. The parameter fit cannot be reproduced from the data folder (`model/sim/fit.py`)

- **What the code does.** `fit.py` reads `history.jsonl` from the data folder (line 23). It estimates the arrival rate from `r["arrivals"]` and the service times from `r["starts"]` with a field `service` (lines 41–58).
- **What the data folder has.** `data/` contains only `events.csv` and `outputs.csv`. There is no `history.jsonl`, and `events.csv` has no `service` field. Service times would have to be derived as depart time minus start time for each id, and `fit.py` does not do this. So `params.json` cannot be regenerated from `data/` with the code as written.
- **Evidence that the parameters are roughly right (not a full check).** Arrivals in the real data number 1254 over 15 days, which is 83.6 per day. The model's arrivals are 12,558 over 150 run-days, which is 83.7 per day, so the overall arrival level agrees. I did not check the 16 per-period rates or the three lognormal parameters against the real events, because that needs a computation I cannot run.
- **What the rule should be.** Make `fit.py` read the real data in `data/events.csv`. Derive service time as depart minus start for each id, and per-period arrival rates from the `arrive` rows (per period, averaged over the 15 days). Keep `params.json` consistent with what the fit produces.

## What I checked

- **Decision logic in `simulator.py` (apart from problem 1).**
  - Dispatch goes in the order server 1, 2, 3 (lines 76–88), and each free technician takes from the jobs it can repair (`CAN`, line 17).
  - Type C jobs are taken first, and within a pool jobs are taken in order of arrival time, then id (lines 67–73). This matches the description.
  - Completions are handled before arrivals at the same instant (lines 159–160), as the code comment says.
  - Technician 3 takes a job only when no specialist is free, as the real data show. For example, in the real data job 4 (type B) arrives at 22.71 and starts with Technician 3 at once, because Technician 2 is busy with job 3, which started at 20.69. Job 2 (type C) starts with Technician 1 at 12.93, which is the first free technician in order.
  - In the model, a free technician takes the waiting type-C job ahead of older A or B jobs. Run 1, day 1: Technician 1 takes job 9 (type C) at 69.65 when it becomes free.
  - There are no breaks; the model's technicians are shown working continuously, as the description requires.
  - The queue is unlimited, and repairs are not interrupted (no preemption code).
- **Arrivals.** Poisson with one rate per half-hour period (lines 135–142), with each type drawn uniformly over A, B and C (`rng.integers(3)`). The total number of arrivals per day agrees with the real data (see problem 2). Arrival times stay within the day (`t < 480`).
- **Repair times.** The code draws lognormal service times per type (line 65), with one set of parameters per type for all technicians. This matches the description. The parameter values in `params.json` are plausible (for example, the median type-C repair is about 5.2 min, and the real type-C job in day 1 took 5.9 min), but I have not verified them (see problem 2).
- **Output definitions.** y1 (mean wait of jobs that start in the period, including zero waits), y2 (share started by Technician 3), y3 (share waiting more than 15 min), and y4 (time-average number waiting, from the queue-length integral) match the definitions in `CLAUDE.md` (lines 190–199 of `simulator.py`). The model's outputs use the same definitions, so the outputs are comparable with `data/outputs.csv`.
- **Not checked.** I could not run the model, so the numbers in `model_results/round1/` are used as recorded. I did not compare individual period values of the model and the real system beyond the examples above.

VERDICT: PROBLEMS FOUND
