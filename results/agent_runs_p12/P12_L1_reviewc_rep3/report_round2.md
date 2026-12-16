# Review of round 2

## Problems found

### 1. The model releases a waiting order when another order arrives; the real warehouse does not

- **What the model does:** `simulator.py` (`_released`, lines 137-142; `offer`, lines 150-164; arrival branch, line 243) lets the head of the pick queue start on a free picker if either (a) it has waited 6.0 minutes, or (b) any other order arrives at that instant (`arriving_id is not None and order["id"] != arriving_id`). So in the model a waiting order is started at the next arrival of another order, typically well before its 6-minute mark. The arriving order itself is never released by its own arrival, so an arrival into an idle picker always waits at least until the next arrival or the 6-minute mark.
- **What the real system does:** the recorded starts follow the 6-minute mark, not the arrivals of other orders.
  - Day 1 (`data/events.csv`): order 1 arrives 3.06 and starts 9.06, although order 2 arrived at 6.27 while picker 1 was free. The start is at 3.06 + 6.00, not at 6.27.
  - Day 1: order 2 arrives 6.27 and starts 12.27, although order 3 arrived at 12.01, before 12.27. Again the start is at its own arrival + 6.00.
  - Day 1: order 9 arrives 43.17 and starts at 43.17 (wait 0.00), so there are also exceptions in which an arriving order starts at once. The model cannot produce this for an arriving order.
  - Day 3: order 1 (arrival 0.33) starts 6.33; order 2 (0.48) starts 6.48; order 4 (13.86) starts 19.86. Each is exactly arrival + 6.00, although other arrivals happened in between.
- **Evidence from the outputs:** in `data/outputs.csv`, y1 equals exactly 6.0 in 47 of 240 periods (about 20%). In `model_results/round2/outputs.csv` it does so in 112 of 2400 periods (about 5%). The model's pick waits are spread between the gaps to the next arrival and the 6-minute mark, so this exact value is rare in the model. In the round-2 events I read (run 1, day 1, first 110 lines), no model pick wait is exactly 6.00. The round-2 model's y1 values in the periods I read (mostly 3 to 6) are close to the real ones (mostly 4.4 to 7). So the averages look similar, but the mechanism behind them does not match.
- **What the rule should be:** the evidence points to a release at arrival + 6.0 minutes for the order at the head of the queue, with picking starting when a picker is free and the order has been released. Arrivals of other orders do not release it. The collector should check this across all 15 days: for each real pick start, compare the start with the order's arrival + 6.0 and with the free time of the picker. The collector should also explain the exceptions (the zero-wait starts such as day 1 order 9, and the early starts such as day 3 order 7 at 3.5 minutes), since a pure 6-minute rule does not cover them. Until that is settled, the builder should remove the "other arrival releases the queue" trigger, since the data do not support it.
- **Confidence:** high that the arrival-release trigger is not what the real system does. Medium on the full release rule, because of the exceptions above.

## What I checked

- **Parameters:** `model/sim/params.json` is unchanged from round 1 (same arrival rates, size values and probabilities, `pick_mu` 1.4209, `pick_sigma` 0.4539, `pack_rate` 0.3984). I did not re-read `fit.py` in this round.
- **Arrivals and sizes:** unchanged from round 1 and consistent with `user_prompt.md` lines 3 (Poisson per period, empirical size distribution).
- **Pack-queue limit:** pickers start only if `len(pack_queue) < 4` (`simulator.py` line 156). This matches `user_prompt.md` line 5.
- **Offer order and FCFS:** `offer` offers pickers 1 and 2, then the packer, repeating until nothing starts (lines 153-164). Packing is first come, first served (`pack_queue.pop(0)`, line 128). This matches `user_prompt.md` lines 6-7.
- **Pick-to-pack handoff and pack end:** a picked order joins the pack queue at its pick end (lines 223-227); a packed order departs at its pack end (lines 228-233). This matches the data description.
- **Check events:** the extra `check` events at arrival + 6.0 (lines 211-213, 234-236) are not written to `events.csv`, so the event log format is unchanged.
- **Aggregates:** y2 (about 12 to 14 minutes) and y4 (about 0.5 to 2) in the periods I read are close to the real values (y2 about 12 to 14, y4 about 0.7 to 3). I did not compute full averages.

VERDICT: PROBLEMS FOUND
