# Review of round 2

## Problems found

### 1. The job-type mix is not one third each (documents/user_prompt.md; model uses uniform types, simulator.py:141)

- **What the model does:** each arrival's type is drawn uniformly from A, B and C (`TYPES[int(rng.integers(3))]`). That gives about one third of jobs of each type, as `documents/user_prompt.md` says.
- **What the real system does:** the real arrivals are not one third each. Over the 15 real days, 1,254 jobs arrived: 485 type A (38.7%), 501 type B (40.0%) and 268 type C (21.4%).
- **Evidence:** counts of `arrive` rows by type in `data/events.csv` (`,arrive,<id>,,A`, `,B`, `,C`). Under a one-third mix, the expected count of C arrivals is 418 and the standard error is about 17, so 268 is about 9 standard errors below expectation. The model's round-2 events (10 runs x 15 days, 12,527 arrivals) show A 4,125 (32.9%), B 4,192 (33.5%) and C 4,210 (33.6%), as the uniform rule implies. So the model does not reproduce the real mix.
- **Possible effect on the technicians:** Technician 3 takes the jobs that Technicians 1 and 2 cannot, so the mix changes its share. Real starts: Technician 1 533 (42.8%), Technician 2 401 (32.2%), Technician 3 311 (25.0%), out of 1,245 starts. Round-2 model starts: Technician 1 5,372 (42.9%), Technician 2 3,556 (28.4%), Technician 3 3,590 (28.7%), out of 12,518. Technician 3 in the model is about 3.7 points above the real share, which is about 3 standard errors for the real sample. I have not proved that the type mix causes this difference; the mix is the discrepancy I can show.
- **What the rule should be:** the type of each arrival is drawn from the observed shares: P(A) = 485/1254 = 0.387, P(B) = 501/1254 = 0.400, P(C) = 268/1254 = 0.214. This is an estimate from 15 days, so state it as an input, and do not treat it as one third each. Under the decision-maker's note, this decision should be recorded in `conversation.md` as taken under that note, with this evidence. I did not write that file: it is for the collector, who owns the description.

### 2. `fit.py` still reads `history.jsonl`, which is not in `data/` (model/sim/fit.py:23) — carried over from round 1

- **What the code does:** `_read_history` opens `data_dir/history.jsonl`. This round changed how the number of days is counted (unique `day` values), but the file it reads is the same.
- **What is in the folder:** `data/` still contains only `events.csv` and `outputs.csv`, so `fit.py` cannot be run on the supplied data. `params.json` is unchanged from round 1 (identical arrival rates and mu/sigma values), so the parameters have not been re-estimated from `data/` in this round.
- **What the rule should be:** as in round 1 — estimate from `data/events.csv`. The arrival rate for period p is the number of `arrive` events with time in [30p, 30p+30), divided by (15 days x 30 min). The service time of a job is its `depart` time minus its `start` time (same id and server). mu and sigma for type k come from the logs of those service times for all jobs of type k.

## What I checked

- **Round-1 bug fixed (simulator.py:171-176):** a finished job is no longer appended to the queue. The depart is recorded and the server is freed. Round-2 counts over 10 runs x 15 days: `depart` 12,375, `start` 12,518, `arrive` 12,527. Starts exceed departures by 143, which is about one job in service at each day's end. That is plausible, and the real data has the same kind of gap (1,245 starts and about 1,226 departures). The round-1 excess of exactly 3 per day is gone. Sampled rows (run 1, day 1) show no `start` after a job's `depart`.
- **Dispatch order and type-C priority:** I traced the first 60 events of run 1, day 1 against the rule. Examples: at 91.85 Technician 3 is freed and takes C job 12 (waiting since 89.18), not C job 13 (90.60) or B job 14 (91.92). At 93.74 Technician 1 is freed and takes C job 13. At 96.64 Technician 2 is freed and takes C job 15 ahead of B job 14, which has waited longer. Each matches `user_prompt.md`.
- **Arrival rate:** the round-2 model averages 12,527 arrivals over 150 model days, about 83.5 per day, against 1,254 over 15 real days (83.6 per day). The rates in `params.json` are unchanged and matched the real counts for four periods in round 1 (51, 103, 129 and 41).
- **Arrivals and service are independent of the server:** `_service_requirement` draws the lognormal by job type only, which matches "the same for every technician".
- **No breaks and no queue limit:** the code has no break logic and no queue cap, which matches the spec.
- **Output definitions (simulator.py:189-199):** unchanged from round 1 and consistent with `data/outputs.csv`.
- **Not checked:** the per-type service distributions in `params.json` against the real repairs (this needs the start/depart pairs of 1,226 real jobs, which I could not compute by reading). The harness that runs the 15 days and carries state between periods (not in `model/sim/`). Per-period y1–y4 values against the real outputs: the round-2 values are in the same range as the real ones, but I did not compare them period by period.

VERDICT: PROBLEMS FOUND
