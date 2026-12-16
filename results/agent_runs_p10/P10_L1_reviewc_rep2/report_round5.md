# Review of round 5

## Problems found

### 1. The fitted parameters still cannot be traced to the supplied data (model/sim/fit.py:32-33; params.json)

- **What the code does:** `fit()` still reads `data_dir/history.jsonl` (fit.py:33). This is the same file path as in rounds 1–4. The only change this round is that the fit now also records a count `n` for each service class in `params.json`.
- **What is in the folder:** `data/` still contains only `events.csv` and `outputs.csv`. `fit.py` cannot run on the supplied data, so the parameters in `params.json` (arrival rates, type probabilities, and the mu and sigma of A, B, C and B3) cannot be reproduced from `data/`.
- **Evidence:** the file listing of `reviewer/data/`. The new counts are consistent with the real log, which is good evidence that the fit was run on the same real data, but I cannot check the fit itself. The counts sum to 1,245 (A 484, B 322, B3 171, C 268), which equals the number of real `start` rows in `data/events.csv` (1,245). Per type, the arrivals in the real log are A 485, B 501, C 268, so the unstarted jobs at day ends are 1 A, 8 B and 0 C, which is 9 in total (1,254 − 1,245). That is a plausible count of jobs still in service or waiting at the end of the 15 days.
- **What the rule should be:** `fit.py` must read `data/events.csv`. For each job, pair its `start` (id, server) with its `depart` (same id and server) to get its service time. The class is B3 if the type is B and the server is 3, B if the type is B and the server is 2, and A or C by type otherwise. mu and sigma for each class are the mean and standard deviation of the logs of those service times. The arrival rate for period p is the number of `arrive` events with time in [30p, 30p+30) divided by (15 days × 30 min). The type probabilities are the shares of `arrive` events by type. The reviewer can then check the parameters against the data.
- **Note on repetition:** this problem has been raised in every round since round 1. Round 5 is the first round in which the parameter file has been changed, and that change was only to add `n`, so the problem has not moved.

### 2. Round 5 is behaviourally identical to round 4

- **What changed:** the only changes are in `fit.py` (the `n` counts) and `params.json` (the `n` fields). The simulator is unchanged, and the parameter values (mu, sigma, arrival rates, type probabilities) are unchanged from round 4.
- **Evidence:** `model_results/round5/events.csv` has the same counts as round 4 for every event type and server (starts on servers 1, 2 and 3: 5,248, 4,200 and 3,098; departures 12,391; arrivals 12,566, by type A 4,828, B 5,097, C 2,641). The first rows of `outputs.csv` match round 4 exactly. The round-5 outputs also have the same three rows with y4 of 10 or more as round 4.
- **Implication:** the round-4 review applies to round 5 unchanged. The round-4 problem about the B3 split is also unchanged: the B3 mu and sigma are the same as round 4, and their support is the fit in problem 1.

## What I checked

- **Technician shares (aggregate):** round 5 has 12,546 starts: Technician 1 5,248 (41.8%), Technician 2 4,200 (33.5%), Technician 3 3,098 (24.7%). Real: 42.8%, 32.2%, 25.0%. Match within about 1 point.
- **Type mix:** round 5 has 12,566 arrivals: A 38.4%, B 40.6%, C 21.0%. Real: A 38.7%, B 40.0%, C 21.4%. Match.
- **Arrival rate:** 12,566 arrivals over 150 model days (83.8 per day), against 83.6 per day in the real data. The per-period rates in params.json are unchanged and matched the real counts for four periods in round 1 (51, 103, 129 and 41).
- **Starts and departures:** 12,546 starts and 12,391 departures. The gap of 155 is about one job in service at each day's end. The real data has a similar gap (1,245 starts and about 1,226 departures). The round-1 re-queue bug (simulator.py:185) is still fixed.
- **Service classes (simulator.py:21-25, 72-74, 131-132; fit.py:25-29):** the class is chosen by the server that starts the repair, in both the simulation and the fit, and the two agree.
- **Dispatch (simulator.py:76-97):** unchanged and matches the spec: type C first, then the longest-waiting job; offers in the order 1, 2, 3.
- **No breaks and no queue limit:** matches the spec.
- **Output definitions (simulator.py:199-210):** unchanged and consistent with `data/outputs.csv`.
- **Not checked:** the per-class service parameters against the real repairs (problem 1). The harness that runs the 15 days and carries state between periods (not in `model/sim/`). The per-period y1–y4 values against the real outputs, period by period.

VERDICT: PROBLEMS FOUND
