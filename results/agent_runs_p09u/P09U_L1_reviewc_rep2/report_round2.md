# Review of round 2

## Problems found

None

## What I checked

- **Round-1 problem fixed.** In round 1, `start()` reset the queue-join time of every waiting caller to the start time, so waits were measured from the previous start. In round 2, `start()` computes `wait = t - c['arr']` from the arrival time and no longer resets anything (`model/sim/simulator.py`, lines 133–135). The rest of `simulator.py` is unchanged from round 1.
- **Fix confirmed on the round-2 log.** Run 1, day 1, period 0 (minutes 0–30) has 17 starts. Using the logged arrive and start times, the waits are 0.878, 0.460, 0.798, 0.747, 1.896, 0.546, 0.969, 1.011, 1.616, 1.451, 0.295 and zeros for the other six starts. The mean is 10.666 / 17 = **0.6274**. `model_results/round2/outputs.csv` reports `y1` = **0.627432** for that period. In round 1 the same period was reported as 0.5827. Caller 9's wait is now 0.546 (it was 0.21 in round 1), and caller 13's is 1.451 (it was 1.39).
- **Event logic (round-2 log, sampled from the start of run 1, day 1).** Starts follow the rules in `documents/user_prompt.md`. Callers 1 and 2 start at once on agents 1 and 2. Caller 3 starts on agent 2 when it frees, with caller 4 still waiting. When agent 1 frees, the head of the queue starts, in FCFS order. Agent 3 is not used when the queue has fewer than 4 callers. The departures and starts match the code.
- **Code logic against `documents/user_prompt.md`** (unchanged from round 1, re-checked): Poisson arrivals at one constant rate; FCFS with no balking or abandonment; lognormal service for all agents; dispatch order 1, 2, 3; Agent 3 joins at 4 or more waiting; after a call Agent 3 takes the longest-waiting caller if one is waiting, and otherwise returns to the back office at once. `y4` is the time average of the queue length. `y2` and `y3` are computed from the corrected waits.
- **Counts against the real log (15 days, 10 runs):**
  - Arrivals: 39562 in the model over 150 day-runs (263.7 per day), against 3945 in the real log over 15 days (263 per day).
  - Starts: 39431 in the model (262.9 per day), against 3944 in the real log (262.9 per day).
  - Departures: 39160 in the model (261.1 per day), against 3927 in the real log (261.8 per day).
  - Agent 3 share of starts: 5041 / 39431 = 12.8% in the model, against 496 / 3944 = 12.6% in the real log.
  - These counts are consistent with the parameters in `params.json` (arrival rate 3945 / 7200 min = 0.5479 per min).
- **Limits of this check:**
  - I did not compare mean wait (`y1`), share waiting more than 2 min (`y3`), or time-average queue (`y4`) across all 240 real periods against all 2400 model periods. I cannot compute those averages by reading alone. On a spot check, day 1 of the real log has a mean `y1` of about 1.88, and run 1 day 1 of the model has about 1.59. One day per run is too noisy to conclude anything from.
  - `service_mu` and `service_sigma` in `params.json` remain unverified by reading. `fit.py` still reads `data/history.jsonl`, which is not in `data/`. This was already noted in round 1 and is not a logic error in the simulator.
  - The end-of-day count of calls still in service (17 in the real log against about 27 expected from the load) was noted in round 1 as weak evidence and is not confirmed. The model does not change it.

VERDICT: NO PROBLEM FOUND
