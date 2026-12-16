# Review of round 1

## Problems found

### 1. Server 2 threshold is 3 waiting, not 5

- **Simulator (and description):** Server 2 starts a customer when it is free and at least 5 customers are waiting (`submission/round1/sim/simulator.py`, `SERVER2_THRESHOLD = 5`; description line 30).
- **Real system:** Server 2 starts when it is free and at least **3** customers are waiting, counting a customer who has just joined the queue.
- **Evidence** (`data/events.csv`, days 1–15, all 16 periods, time groups replayed from the recorded state):
  - Server 2 made 1,071 starts. The number waiting just before each start was 3 (739 starts), 4 (153), 5 (98) and 6 (81). No Server 2 start ever had 0, 1 or 2 waiting.
  - Of the 739 starts with 3 waiting, 517 were triggered by an arrival and 222 by a Server 2 departure. Both trigger types are in the description.
  - In the other direction, Server 2 was idle after a trigger event with 0, 1 or 2 waiting many times (arrivals: 851, 883, 827; Server 2 departures: 45, 184, 288), and never idle with 3 or more waiting.
  - Example: day 1, period 3, t = 3.419. Customer 4 arrives while Server 1 serves customer 1 and customers 2 and 3 wait, so 3 are waiting. Server 2 starts customer 2 at once. The description's rule would leave Server 2 idle.
- **Rule:** when Server 2 is free and the number waiting (including a customer who has just arrived) is at least 3, Server 2 starts service. The two trigger moments (Server 2 becomes free; a customer joins the queue) are correct as written. Note that Server 1 is busy whenever the queue is non-empty, so this is equivalent to "at least 4 in the system while Server 2 is idle". The data cannot tell these two phrasings apart, and both give identical behaviour.

### 2. Server 2 takes the head of the queue (FIFO), not the tail (LIFO)

- **Simulator (and description):** Server 2 takes the tail (`queue.pop()`, description lines 32 and the user's brief).
- **Real system:** Server 2 takes the **head** of the queue, the customer who has waited longest, the same as Server 1.
- **Evidence:** All 1,071 Server 2 starts took the head (queue position 0). With 3–6 waiting, the tail would have been position 2–5, so this is not ambiguous.
  - Day 1, period 3, t = 3.419: queue is [2, 3, 4]. Server 2 starts customer 2 (the earliest arrival); customer 4 (the most recent) keeps waiting.
  - Day 1, period 3, t = 5.320: Server 2 finishes customer 2 and starts customer 6 from queue [6, 7, 8]; the tail, customer 8, is not taken.
- **Rule:** when Server 2 starts, it takes the customer at the head of the queue (first in, first out), as Server 1 does.

### Combined effect on the outputs

I replayed all 240 recorded periods through the builder's simulator (`submission/round1/sim/simulator.py`). Each period used its recorded starting state, recorded arrivals and recorded service times, so the only differences can come from the logic.

- Start/depart sequence and all outputs matched the recording in only **76 of 240** periods.
- Errors (simulator minus recorded): y1 mean +0.71 min (max |error| 3.74); y2 mean −0.078 (max 0.30); `n_balk` differs in 37 periods.
- With only the two changes above (threshold 3 and head-of-queue pick), and nothing else changed, the replay matches the recording in **240 of 240** periods for y1, y2, `n_balk` and the start/depart sequence. This shows the two rules above account for all of the logic error on this data. The scratch copy is `tmp/scratch_sim_fifo3.py`.

## What I checked

- **Balking and capacity.** Every balk in the log happens with exactly 8 in the system (114 balks). No customer arrives or starts with 8 in the system. Balked customers are counted in the arrival rate fit, consistent with the description.
- **Server 1 rule.** Every Server 1 start in the log took the head of the queue (0 violations). Server 1 never starts with an empty queue.
- **Server 2 trigger moments.** The log has Server 2 starts only after arrivals and Server 2 departures, which is what the description says. No Server 2 start follows a Server 1 departure. (Problems 1 and 2 above are about the threshold and pick, not the trigger moments.)
- **Event ordering.** Departures before arrivals at the same time, and the start rules applied after each event, are consistent with the replay (the replay reproduces the recorded ordering exactly under the corrected rule).
- **Residual service in the state.** Read the code against the description: the inverse-CDF draw `u ~ U(F(e), 1)`, `T = F⁻¹(u)`, remaining `T − e`, and the use of `rng` are correct. The recorded data do not exercise this path: all 225 in-service states in `data/history.jsonl` carry `total`, so it is not tested by the replay.
- **Model log.** `model_log/round1.csv` is consistent with the builder's code: Server 2 starts there only with 5 or 6 waiting and always from the tail, as the code says. The discrepancy is between the description and the real system, not between the code and the log.
- **Service input model.** `fit.py` gives mu = 0.30548, sigma = 0.55227 (recomputed independently; matches `params.json`). Pooled lognormal KS: D = 0.015, p = 0.27. Server 1 durations: KS p = 0.35; Server 2 durations: KS p = 0.81. Two-sample KS Server 1 vs Server 2 durations: p = 0.43, so one shared distribution is supported.
- **Arrival input model.** `arrival_rate` equals arrivals / (30 min × 15 days) for each period, as the description specifies. Within each period, arrival times pooled over days are consistent with uniform (KS p = 0.09 over all periods; no period below p = 0.08). Daily counts per period have dispersion (variance/mean) close to 1, with no evidence of overdispersion after the chi-square test (all p between 0.02 and 0.98, no pattern).
- **Free-run balks (corrected rule).** Simulating each recorded period from its recorded state with random arrivals and service, the expected total balks over the 15 days is about 89 (sd 17), against 114 recorded (probability of ≥ 114 is about 0.08). Not significant, so I do not report it as a problem. Free-run y2 per period is close to the recorded values.
- **Interface.** `simulate_period` with `record=True` returns events in the required tuple format and the state with `ids`; the corrected copy reproduced the recorded start/depart sequence in all 240 periods. I did not test the `t_start`/`t_stop` partial-window path or non-recorded `ids`.

Scratch scripts and copies are in `tmp/` (`check_rules.py`, `s2_rule.py`, `s2_candidates.py`, `replay.py`, `inputs.py`, `freerun.py`, `balk_spread.py`, `scratch_sim_fifo3.py`). Nothing in `documents/`, `description/`, `data/`, `submission/` or `model_log/` was changed.

VERDICT: PROBLEMS FOUND
