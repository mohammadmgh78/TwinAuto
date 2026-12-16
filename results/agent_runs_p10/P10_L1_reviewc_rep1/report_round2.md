# Review of round 2

## Problems found

### 1. Technician 3 takes a larger share of repairs in the model than in the real shop

- **What the model does.** Technician 3 is the fallback for jobs that no free specialist can take. In `model_results/round2/events.csv`, 28.7% of starts are by Technician 3: 3,590 of 12,518 starts over the 10 runs × 15 days. Runs 2–5 alone give 28.4% (1,401 of 4,937).
- **What the real system does.** In `data/events.csv`, 25.0% of starts are by Technician 3: 311 of 1,245 starts over 15 days.
- **Why I think it matters.** The real share has a sampling error of about ±1.2 points (one 15-day record of 1,245 starts). A 95% interval is roughly 22.6% to 27.4%. The model's 28.5% lies outside it. Runs 2–5 agree with the pooled figure, which suggests a systematic gap rather than run-to-run noise (I did not split out runs 1, 6–10). I cannot run the model to test it, so I do not know yet which input causes it.
- **What to check, and what the rule should be.** The likely cause is the repair-time inputs in `params.json`, which are the same as round 1 and which I could not verify (see problem 2). If the model's repairs for types A and B last longer than the real ones, the specialists stay busy longer and more jobs fall to Technician 3. The collector should compare the real repair times by type (depart minus start, per id, from `data/events.csv`) with the lognormal parameters, and then the per-type Technician 3 share in the real data with the model's. The dispatch rule itself (Technician 3 only when no free specialist can take the job) is shown correct in the checks below, so I do not expect the fix to be in the dispatch logic.

### 2. The parameter fit still cannot be reproduced from the data folder (`model/sim/fit.py`)

- **Unchanged from round 1.** `fit.py` still reads `history.jsonl` from the data folder (line 23). `data/` contains only `events.csv` and `outputs.csv`. `fit.py` also still expects a `service` field on each `starts` entry, which `events.csv` does not have. The round-2 change in `fit.py` (counting days from a set of `day` values, and skipping starts without `service`) does not fix this. `params.json` has the same values as in round 1, so the parameters are still not shown to come from the data.
- **What the rule should be.** Read `data/events.csv` directly. Per-period arrival rate: arrivals in period p summed over the 15 days, divided by (15 × 30 min). Service time per id: depart time minus start time. Then fit the lognormal per type from these durations. Write the fitted values into `params.json`, and keep the fit reproducible from `data/`.

## What I checked

- **Round 1 problem fixed.** Completed repairs now leave the shop: the `depart` branch (simulator.py lines 171–176) records the event and sets the server free, without adding the job back to the queue. In round 2 the counts over 150 run-days are 12,527 arrivals, 12,518 starts and 12,375 departs. Starts match arrivals, and departs are slightly lower, which is what I would expect from jobs still in repair at the end of each day. Round 1 had 34,337 departs for 12,558 arrivals.
- **Day-level behaviour now resembles the real shop.** Run 1, day 1 has y1 between 0 and 10.3 min, y2 between 0 and 0.6, and y4 between 0 and 1.75. The real day 1 has y1 between 0 and 20.8 min, y2 between 0.2 and 0.5 in most periods, and y4 between 0 and 3.9. Round 1 gave y1 of 408 min by period 15 in the same run; that is gone.
- **Dispatch logic (unchanged, checked).** Dispatch goes in the order server 1, 2, 3 (lines 76–88). Each free technician takes jobs it can repair (`CAN`, line 17). Type-C jobs go first, then the oldest job, ordered by arrival time and id (lines 67–73). Completions are handled before arrivals at the same instant (lines 159–160). Technician 3 is used only when no specialist is free. In the real data, job 4 (type B) starts with Technician 3 at 22.71 because Technician 2 is busy with job 3 (started at 20.69).
- **No breaks, unlimited queue, no preemption.** The code has no break logic and no queue limit, and repairs are never interrupted. The technicians run continuously in the model events.
- **Arrivals.** Poisson with one rate per half-hour period (lines 135–142), and types drawn uniformly over A, B and C. The total arrivals agree with the real data: 12,527 / 150 = 83.5 per day in the model, and 1,254 / 15 = 83.6 per day in the real data.
- **Output definitions.** y1, y2, y3 and y4 are computed as in round 1, and they match the definitions in `CLAUDE.md`.
- **Not checked.** I could not run the model. The per-period values and the per-type repair-time distributions were not compared in full, because that would need a computation I cannot run by reading. The Technician 3 share in problem 1 is a pooled comparison; I did not check it period by period.

VERDICT: PROBLEMS FOUND
