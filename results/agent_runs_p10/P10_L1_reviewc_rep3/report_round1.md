# Round 1 review

## Problems found

### 1. Completed jobs are put back into the queue and repaired again

- **What the model does:** when a repair finishes, `simulator.py` records the `depart` event and then appends the finished job to `shop.queue` (lines 171-177, the `kind[0] == "c"` branch, with `"q": t`). The job is never removed from the system. `dispatch()` (line 185) then picks it up again, because it is the earliest-arrived waiting job, and starts a new repair for it. A job therefore cycles through repair, depart, start, depart, and so on for as long as the window lasts.
- **What the real system does:** each job is repaired once. It departs when its repair ends and leaves the shop. Only jobs that have not yet started wait in the queue. In `data/events.csv` every job has one `start` and one `depart`. Real arrivals: 1,254. Real departures: 1,226 (the 28 missing are jobs still in repair at the end of their day).
- **Evidence:**
  - `model_results/round1/events.csv`, run 1, day 1: job 9 departs more than 60 times (for example at 76.15, 83.22, 88.53, 96.06, 102.23, 111.04, 116.00, 120.81 min), each time followed by `start,9,1` at the same instant. Job 1 is also re-started on server 1 at 9.13 min right after its own `depart` at 9.13.
  - Across all 10 runs, the model log has 34,337 `depart` events against 12,558 `arrive` events, about 2.7 departures per job. The real log has 1,226 departures against 1,254 arrivals.
  - Because re-queued jobs keep their original arrival time, they are always served first under FIFO. The queue therefore grows during the day. Run 1, day 1: y1 rises from 5.9 min in period 0 to 408 min in period 15, and y4 rises from 0.3 to 101 jobs. Real day 1 never exceeds y1 = 20.8 min or y4 = 3.7 (for example, real period 5 has y1 = 20.8 and y4 = 3.7).
  - The same pattern holds in every run and day: y1 and y4 keep growing, with values in the tens to hundreds, while the real outputs stay mostly between 0 and 20 minutes.
- **What the rule should be:** when a repair finishes (line 171 branch), record the `depart` event and drop the job from the system. Do not add it to `shop.queue`. Only jobs that have arrived and not yet started a repair should be in the queue. Jobs still in repair at the end of a period stay in service with their remaining time, as already implemented for `state["servers"]`. The queue must contain waiting jobs only.

## What I checked

- **Arrivals:** the model generates about 83.7 arrivals per day (12,558 over 10 runs × 15 days), against 1,254 / 15 = 83.6 per day in the real log. The aggregate arrival volume matches. The per-period rates in `params.json` were not checked in detail (see below).
- **Arrival process (code):** exponential inter-arrival times with the rate of the current period (`simulator.py` lines 135-142), and a uniform type from A, B, C (line 141). Both match the description.
- **Type-to-technician eligibility:** `CAN` (line 17) matches the description: Technician 1 takes A and C, Technician 2 takes B and C, Technician 3 takes A, B and C.
- **Priority (code):** `_choose` (lines 67-73) takes the type-C job that has waited longest if one exists, otherwise the job that has waited longest. This matches the description.
- **Dispatch order (code):** `dispatch` (lines 75-88) offers free technicians in the order 1, 2, 3, and each takes the job chosen for it. This matches the description.
- **Event order (code):** completions are handled before arrivals at the same instant (line 159). Arrivals in a period are generated and processed in order.
- **Repair times (code):** the service time is lognormal with the parameters of the job type, the same for every technician (lines 64-65). This matches the description. The real-log durations I looked at are plausible against the fitted values. For example, real type-C repairs took 5.9, 8.3 and 5.7 minutes, and the C median in `params.json` is about 5.2 minutes.
- **No breaks (code and real data):** the code has no break or idle logic, so technicians work continuously. In the real log, Technician 3 was busy from 102.31 to 139.35 minutes (jobs 16 and 23), with no gap, while jobs 22 and 23 waited. Technician 2 took job 22 at 137.73 as soon as it became free. I found no real case in this sample of a free qualified technician leaving a job waiting.
- **Queue and output definitions (code):** the queue is unlimited (no cap in `_choose` or `dispatch`). `y1` (waits of jobs that start in the period), `y2` (share of starts by Technician 3), `y3` (share waiting more than 15 minutes) and `y4` (time-average number waiting, integral in lines 168 and 187) are computed as described.
- **Not verified:**
  - `model/sim/fit.py` reads `history.jsonl`, but `data/` contains only `events.csv` and `outputs.csv`. I cannot confirm that `params.json` came from the real data via this script. I did not recompute the per-period arrival rates or the lognormal MLEs from the raw log, because I cannot run code.
  - The per-period arrival rates in `params.json` were not checked one by one against the real log.
  - Problem 1 hides any effect of the parameters on the outputs, so parameter errors cannot be judged from this round's results.

VERDICT: PROBLEMS FOUND
