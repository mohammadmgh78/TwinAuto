# Review of round 1

## Problems found

### 1. Picking starts too early: the model has no pick-start delay, the real warehouse waits about 6 minutes

- **What the model does:** `simulator.py` (`offer`, `_start_picker`, lines 136-148 and 114-124) starts an order on a free picker at the moment the order arrives or a picker/packer frees up. A picker that is idle when an order arrives starts it with wait 0. `fit.py` and `params.json` contain no delay parameter.
- **What the real system does:** when a picker is idle, most orders still wait about exactly 6.0 minutes between arrival and start of picking.
  - Day 1 (`data/events.csv`): order 1 arrives 3.06, starts 9.06 (wait 6.00); order 2 arrives 6.27, starts 12.27 (6.00); order 3 arrives 12.01, starts 18.01 (6.00); order 4 arrives 15.00, starts 21.00 (6.00); order 5 arrives 19.20, starts 25.20 (6.00); order 6 arrives 33.19, starts 39.19 (6.00). Picker 1 and picker 2 were idle for most of these waits.
  - Day 3: order 1 arrives 0.33, starts 6.33 (6.00); order 2 arrives 0.48, starts 6.48 (6.00); order 3 arrives 12.21, starts 18.21 (6.00); order 4 arrives 13.86, starts 19.86 (6.00); order 5 arrives 47.50, starts 53.50 (6.00); order 6 arrives 47.92, starts 53.92 (6.00); order 8 arrives 67.76, starts 73.76 (6.00); order 9 arrives 69.17, starts 75.17 (6.00); order 11 arrives 83.51, starts 89.51 (6.00); order 12 arrives 87.83, starts 93.83 (6.00); order 15 arrives 100.33, starts 106.33 (6.00).
  - Not every real wait is 6.00. Some orders start early or late: day 1 order 7 arrives 41.35 and starts 43.17 (1.8); day 1 order 9 arrives 43.17 and starts at once (0.0); day 3 order 7 arrives 65.65 and starts 69.17 (3.5); day 3 order 10 waits 4.9 and order 13 waits 4.2. So the real rule is not a plain fixed delay. I could not pin down the exact mechanism from the events I read.
- **Evidence from the outputs:** `data/outputs.csv` has y1 (mean pick wait) around 4.4 to 7 in most periods, with many values exactly 6.0 (for example day 1 periods 0, 1, 8, 13, 14, 15). `model_results/round1/outputs.csv` has y1 mostly between 0 and 2, and is exactly 0.0 in many periods (for example run 1, day 1, periods 6, 12, 14). Over the periods I read, the model's y1 is roughly a third of the real value or less. The model's y4 (time-average queue for picking) is also much lower: real values are about 0.7 to 3 in most periods, model values are mostly 0.0 to 0.5.
- **Effect on y2:** real y2 (arrival to end of packing) is about 12 to 14 minutes. The model's y2 is about 7 to 10 minutes in most periods. The gap is consistent with the missing pick-wait.
- **What the rule should be:** the documents say "a picker who is free starts the order that has waited longest as soon as there is one" (`documents/user_prompt.md` line 4). The recorded data contradict this for an idle picker: most orders that arrive while a picker is idle do not start until about 6 minutes after arrival. The collector should (a) confirm this from all 15 days of `data/events.csv` (for each start, compare start time with arrival time and with the free time of the picker), (b) describe the delay rule that the data support, and (c) decide whether the 6-minute delay is a fixed lag per order, a release rule, or something else. The builder should then add that rule and refit the pick-related inputs. Because the decision maker's note says to follow the evidence, I have not kept the document's immediate-start rule for this part.
- **Confidence:** high that the model is too fast. Medium on the exact form of the delay rule, which needs checking across all days.

## What I checked

- **Arrivals:** `model/sim/simulator.py` (lines 166-179) generates a Poisson process per 30-minute period with rate `arrival_rates[p]`, and the order size is drawn from the empirical `size_values`/`size_probs`. This matches `user_prompt.md` lines 3. Day 1 real arrivals in period 0 (5 orders in 30 minutes) match the fitted rate for period 0 (0.1667 per minute).
- **Order sizes:** `params.json` size values 1-9 and 12, with probabilities that sum to 1. Real sizes in the events I read are in the same range.
- **Queue and offer order:** `offer` (lines 136-148) offers pickers 1 then 2, then the packer, and repeats until nothing starts. This matches `user_prompt.md` line 7.
- **Pack-queue limit:** pickers start only if `len(pack_queue) < 4` (line 141). This matches "4 or more orders waiting in the pack queue" (`user_prompt.md` line 5). The packing order is first come, first served (`pack_queue.pop(0)`, line 127).
- **Pick-to-pack handoff:** a picked order joins `pack_queue` at its pick end (lines 204-208), as in the data description.
- **Pick distribution:** `fit.py` fits one lognormal to all pick times (`pick_mu` 1.42, `pick_sigma` 0.45, mean about 4.6 minutes). Real pick durations in the events I read (for example 6.0, 3.5, 6.9, 5.2, 4.0, 2.6 minutes) have a similar mean.
- **Pack distribution:** exponential with `pack_rate` 0.398 per minute (mean about 2.5 minutes). Real packing durations in the events I read (for example about 3.1 and 2.6 minutes) are in the same range.
- **Run conditions:** the model's outputs have 10 runs per day over days 1-15, with the expected columns. One period (run 3, day 10, period 15) has `NaN` for y1 and y3, which is correct when no order starts picking in that period.
- **Not checked:** `fit.py` reads `history.jsonl`, which is not in `data/`. I could not confirm from this folder that `params.json` was fitted from `data/`. This does not change the verdict, but the collector should know.

VERDICT: PROBLEMS FOUND
