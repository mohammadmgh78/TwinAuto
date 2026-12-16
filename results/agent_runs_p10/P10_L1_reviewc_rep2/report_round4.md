# Review of round 4

## Problems found

### 1. The service-time parameters, including the new B3 class, cannot be traced to the data (model/sim/fit.py:32; params.json `service`)

- **What the model does:** this round splits type B repairs into two service classes. Type B repaired by Technician 3 uses its own lognormal, B3 (mu = 2.677, sigma = 0.880, mean about 21 min). Type B repaired by Technician 2 uses class B (mu = 2.374, sigma = 0.460, mean about 12 min). The fit is meant to estimate these from `starts` lists in `history.jsonl` (fit.py:32-33).
- **What the real shop shows:** I cannot check these values. `history.jsonl` is not in `data/`, which contains only `events.csv` and `outputs.csv`, so `fit.py` cannot run on the supplied data. This problem was raised in rounds 1, 2 and 3 and has not been fixed. Round 4 adds a new class (B3) that depends on this same missing fit.
- **Evidence I could check:** in the real log on day 1, two type-B repairs by Technician 3 took about 26.8 min (job 4, started 22.71, departed 49.52) and about 5.1 min (job 10, started 64.99, departed 70.05). Two samples are not enough to estimate a lognormal, so this does not confirm or contradict B3. I also could not check the B-by-Technician-2 values.
- **What the aggregate does show:** the round-4 starts by technician now match the real shares, which the round-3 model did not: Technician 1 41.8% (real 42.8%), Technician 2 33.4% (real 32.2%), Technician 3 24.7% (real 25.0%). Round 4 has 12,546 starts. The B3 split is a plausible explanation for the round-3 gap, but the aggregate match alone does not show that B3 is the right mechanism, since other changes could produce the same shares.
- **What the rule should be:** `fit.py` must read `data/events.csv`. For each job, pair its `start` (id, server) with its `depart` (same id and server) to get its service time. The service class is B3 if the type is B and the server is 3, B if the type is B and the server is 2, and A or C by type otherwise. mu and sigma for each class are the mean and standard deviation of the logs of those service times. The B3 split should be justified with the real per-class counts and log-means, and should be reported alongside the B values, so that the reader can see how much of the Technician 3 effect it explains.

## What I checked

- **Technician shares (aggregate):** as above. Round 4 matches the real shares for all three technicians within about 1 point.
- **Type mix:** round 4 has 12,566 arrivals: A 4,828 (38.4%), B 5,097 (40.6%), C 2,641 (21.0%). Real: A 38.7%, B 40.0%, C 21.4%. Match.
- **Arrival rate:** 12,566 arrivals over 150 model days (83.8 per day), against 83.6 per day in the real data. The per-period rates in params.json are unchanged and matched the real counts for four periods in round 1.
- **Starts and departures:** 12,546 starts and 12,391 departures. The gap of 155 is about one job in service at each day's end, which matches the real data (about 1,245 starts and 1,226 departures). The round-1 re-queue bug (simulator.py:185) is still fixed.
- **Service-class logic (simulator.py:21-25, 72-74, 131-132):** the B3 class is selected by the server that starts the repair, in `_service_requirement` and in the in-service remaining-time path. The code is correct as written. I checked that the class is chosen by the server that starts the job, not by the job, which is the intended rule.
- **Dispatch (simulator.py:76-97):** unchanged since round 2 and matches the spec: type C first, then the longest-waiting job; offers in the order 1, 2, 3.
- **Queue levels:** round 4 has 3 output rows with y4 of 10 or more (out of 2,400 rows). The real data has none (maximum 8.6). The model's queue is in a plausible range, and it is not building up.
- **No breaks and no queue limit:** matches the spec.
- **Output definitions (simulator.py:199-209):** unchanged and consistent with `data/outputs.csv`.
- **Not checked:** the B3, B and other per-class service parameters against the real repairs (see problem 1). The harness that runs the 15 days and carries state between periods (not in `model/sim/`). The per-period y1–y4 values against the real outputs, period by period.

VERDICT: PROBLEMS FOUND
