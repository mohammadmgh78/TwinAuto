# Review of round 1

## Problems found

### 1. Orders are picked as soon as a picker is free; the real system holds them back

- **What the model does.** An order joins the pick queue at its arrival, and a free picker starts it at once (`model/sim/simulator.py`, `_Run.offer`, lines 136–148). In `model_results/round1/events.csv`, run 1, day 1, orders arriving to idle pickers start with a wait of 0. For example, order 1 arrives at 3.10 and starts at 3.10; order 6 arrives at 21.97 and starts at 21.97.
- **What the real system does.** An order cannot be picked straight away. In `data/events.csv`, waits cluster at exactly 6.00 minutes even when pickers are idle:
  - Day 1: order 6 arrives at 33.19 while picker 1 has been idle since 29.25 and picker 2 since 26.22. Its pick starts at 39.19 (wait 6.00).
  - Day 1: order 10 arrives at 47.28 and starts at 53.28; order 11 arrives at 52.84 and starts at 58.84; order 12 arrives at 59.96 and starts at 65.96 (each wait 6.00).
  - Day 15: order 5 arrives at 23.00 and starts at 29.00 (wait 6.00).
  - Some orders start earlier than 6 minutes, and each of those starts exactly when a later order arrives. Day 1: order 7 arrives at 41.35 and picker 1 is free from 41.82, but it starts at 43.17, the moment order 9 arrives (wait 1.82). Day 1: order 28 starts at 135.26, the moment order 30 arrives. Day 15: order 1 arrives at 8.25 and starts at 12.43, the moment order 3 arrives; order 2 arrives at 11.90 and starts at 14.50, the moment order 4 arrives.
- **Effect on the outputs.** Real `outputs.csv` has y1 near 6 minutes in most periods, for example day 1 period 0 (y1 = 6.0), day 1 period 3 (5.61) and day 2 period 5 (9.03). The model's day 1 y1 values are near 0–2 (e.g. 0.02, 1.50, 0.03, 2.07, 2.15, 0.24, 0.00, 1.08). Over day 1 the model's mean y1 is about 0.7 minutes against about 5.7 real, and its mean y2 is about 9.4 minutes against about 13.1 real. The real y4 (queue length) is about 1 to 2 orders in most periods, while the model's is mostly below 0.5. y3 (share waiting over 10 minutes) is almost always 0 in the model, while the real system has several periods above 0.5.
- **What the rule should be.** Each order k is released to picking at

  `r_k = min(a_k + 6, a_(k+2))`

  where `a_k` is the arrival time of order k and `a_(k+2)` the arrival of the order two places later in the day's arrival order. A picker takes only released orders, FIFO among them, and only when free and when the pack queue rule allows (fewer than 4 waiting). Equivalently, at most two orders are held unreleased, and the oldest is released when a third arrives; in any case an order is released after 6 minutes. I checked this on about 40 real orders from days 1 and 15 and every start matched. I have not checked all 15 days, so the 6 and the 2 are estimates to be confirmed.
  - Other documented rules (the pack-queue limit of 4, packer FIFO, offer order) are not contradicted by this evidence.

### 2. The event log leaves out picker departures

- **What the model does.** `simulator.py` appends `start` events for pickers and the packer, `arrive` events, and `depart` events only for the packer (lines 122, 133, 212, 219). Round-1 `events.csv` has about 4 rows per order.
- **What the real system does.** `data/events.csv` has `depart` rows for servers 1 and 2 as well (e.g. `1,15.022223,depart,1,1,`), and about 5 rows per order. `CLAUDE.md` says the picking end is not a separate event, but the real log contains one, and the column specification says `depart` has servers 1, 2 or 3.
- **Effect.** The model's log cannot be compared row-for-row with the real log, and any check that reads picker-end times from the log will fail. This does not change the model's outputs.
- **What the rule should be.** Log a `depart` row with server 1 or 2 when each pick ends, in the same format as the real log.

## What I checked

- **Arrivals.** Real log: 1,594 arrivals over 15 days. Round-1 model: about 1,600 per run (16,005 over 10 runs). Period 0 (0–30 min): 75 real against about 77 per run. Period 3 (90–120 min): 133 real against about 134 per run. Arrival counts match the fitted Poisson rates.
- **Order sizes.** Not checked. `params.json` has the empirical size distribution, but the real sizes were not tabulated.
- **Pick and pack times.** Not verified against the data. `fit.py` reads `history.jsonl`, which is not in `data/`, so the parameters cannot be recomputed from what I have. A spot check of 7 real picks on day 1 gave a mean of about 5.4 minutes against the model's fitted mean of about 4.6; the sample is too small to call this a problem. Real pack durations on day 1 were 0.9–5.0 minutes, plausible for the exponential with mean about 2.5.
- **Offer logic in code.** `simulator.py` matches the documented rules as written: pickers start only while the pack queue holds fewer than 4 (line 141); the packer takes the pack queue FIFO (line 127); the offer order is picker 1, picker 2, packer, repeated until nobody starts (lines 137–148). The problem in section 1 is that a released order is offered at arrival, not after the release delay.
- **Pick waits and release.** Checked as above: on day 1 and day 15 the real starts match the release rule in section 1, and the model's starts at idle pickers do not.

VERDICT: PROBLEMS FOUND
