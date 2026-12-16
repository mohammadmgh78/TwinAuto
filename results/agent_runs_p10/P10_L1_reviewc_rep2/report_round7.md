# Review of round 7

## Problems found

### 1. `fit.py` cannot run on the supplied `data/events.csv`: it reads a `period` column that does not exist (model/sim/fit.py:62, 89)

- **What the code does:** the arrival count and the service-time start times use `e["period"]` (fit.py:62 and fit.py:89). This round moved the arrival count to `events.csv`, which is what I asked for in earlier rounds.
- **What the real file contains:** the header of `data/events.csv` is `day,time,event,id,server,type`. There is no `period` column. The `grep` for the word `period` in the file returns no matches.
- **Consequence:** `fit()` raises `KeyError: 'period'` on the first `arrive` row of `data/events.csv`. The parameters in `params.json` therefore did not come from running this `fit.py` on `data/`. The values shown in `params.json` are close to the round-6 values (differences at about the 9th significant digit), which suggests that they were produced by a different run or source. I cannot tell which.
- **What the rule should be:** derive the period from the time, not from a column. The period is `int(float(e["time"]) // 30)`, since `time` is minutes from the start of the day and periods are 30 minutes. The same applies at fit.py:89, where the day-relative time is `30 * period + time`; that term should be `float(e["time"])` directly, because `time` is already in minutes from the start of the day. Then the fit can be run on `data/` and the reviewer can check its output.

### 2. `fit.py` still depends on `history.jsonl`, which is not in `data/` (fit.py:36, 52, 73–75, 97–102)

- **What the code does:** `history.jsonl` is still read for three things: the number of days (`n_days`, fit.py:52), the type counts (`r["arrivals"]`, fit.py:73–75), and the service times of repairs in progress at day end (fit.py:97–102).
- **What is in the folder:** `data/` contains only `events.csv` and `outputs.csv`, so the fit cannot run on the supplied data. This problem was raised in rounds 1–6. The arrival rates and service times now have an events-based source, but the other three quantities do not.
- **Evidence for the in-progress case:** the real `events.csv` has no `depart` for repairs still in progress at day end, so their service times are censored. The `service` values in `history.jsonl`, if used, must be the full service times, which cannot be checked from the supplied files. Using them as if they were observed completions would bias the B3 and other service parameters. I cannot tell whether the current code does this, because the source file is missing.
- **What the rule should be:** the number of days is the number of distinct `day` values in `events.csv`. The type counts are the `arrive` events by `type` in `events.csv`. The service-time estimate uses only completed repairs (start and depart in `events.csv`), which are the only ones the real data shows. Repairs in progress at day end are right-censored and should be excluded from the log-mean and sigma, or handled by a censored-likelihood method, and the choice should be stated in the description.

### 3. Round 7 is behaviourally identical to rounds 4–6

- **What changed:** only `fit.py` (events-based arrival counts and the in-progress repair logic) and the tiny differences in `params.json` described above. The simulator is unchanged.
- **Evidence:** `model_results/round7/events.csv` has the same counts as rounds 4–6 for every event type and server: starts on servers 1, 2 and 3 are 5,248, 4,200 and 3,098; departures 12,391; arrivals 12,566, by type A 4,828, B 5,097, C 2,641. The first rows of `outputs.csv` match the earlier rounds, including the blank row at period 1 of day 2.
- **Implication:** the round-4 and round-5 findings about the B3 split and the aggregate shares apply here unchanged. Those shares are the same as before, so the parameter changes have not moved the simulation.

## What I checked

- **Technician shares (aggregate):** round 7 has 12,546 starts: Technician 1 5,248 (41.8%), Technician 2 4,200 (33.5%), Technician 3 3,098 (24.7%). Real: 42.8%, 32.2%, 25.0%. Match within about 1 point.
- **Type mix:** round 7 has 12,566 arrivals: A 38.4%, B 40.6%, C 21.0%. Real: A 38.7%, B 40.0%, C 21.4%. Match.
- **Arrival rate:** 12,566 arrivals over 150 model days (83.8 per day), against 83.6 per day in the real data. The per-period rates in params.json are unchanged and matched the real counts for four periods in round 1 (51, 103, 129 and 41).
- **Starts and departures:** 12,546 starts and 12,391 departures. The gap of 155 is about one job in service at each day's end. The real data has a similar gap (1,245 starts and about 1,226 departures). The round-1 re-queue bug (simulator.py:185) is still fixed.
- **Service classes (simulator.py:21-25, 72-74, 131-132; fit.py:28-32):** the class is chosen by the server that starts the repair, in both the simulation and the fit.
- **Dispatch (simulator.py:76-97):** unchanged and matches the spec: type C first, then the longest-waiting job; offers in the order 1, 2, 3.
- **No breaks and no queue limit:** matches the spec.
- **Output definitions (simulator.py:199-210):** unchanged and consistent with `data/outputs.csv`.
- **Not checked:** the per-class service parameters against the real repairs (problems 1 and 2 block this). The harness that runs the 15 days and carries state between periods (not in `model/sim/`). The per-period y1–y4 values against the real outputs, period by period.

VERDICT: PROBLEMS FOUND
