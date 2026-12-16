# Review of round 2

## Problems found

### 1. Packing times are exponential in the model; the real packing times are much less spread out

- **What the model does.** Pack times are drawn from an exponential distribution with rate 0.398 per minute, so the mean is 2.51 minutes and the coefficient of variation is 1 (`simulator.py:113-114`; `params.json`, `pack_rate`).
- **What the real system does.** The real packing times are concentrated around 2 to 3 minutes. I measured them from the real `events.csv` as the gap between the packer `start` and the packer `depart` for the same order:
  - Day 1, 26 orders: mean 2.33 min, range 0.90 to 6.64.
  - Day 2, 36 orders: mean 2.65 min, range 0.91 to 4.81.
  - Combined, 62 orders: mean 2.52 min. Only 2 are under 1 minute and only 3 are over 4 minutes.
- **Why it matters.** An exponential with the same mean would give about 20 packs under 1 minute (observed 2) and about 13 over 4 minutes (observed 3). The real coefficient of variation is about 0.4, against 1 in the model. The mean is right, so the difference is in the spread.
- **Evidence in the outputs.** The round-2 model's outputs have heavier tails than the real ones:
  - `y2` (time from arrival to end of packing) of 20 or more: 14% of model periods (344 of 2,400) against 4% of real periods (10 of 240). `y2` under 12: 19.5% of model periods against 14% of real.
  - `y1` (mean pick wait) of 10 or more: 7% of model periods (163 of 2,400) against 3% of real (7 of 240).
  - The likely mechanism is that the more variable packer builds longer queues, which blocks pickers through the pack-queue limit of 4 and lengthens time in system. I have not confirmed this by simulation, since I cannot run the model.
- **What the rule should be.** Packing times should have the same mean (about 2.5 minutes) but much lower variance. A lognormal with mean 2.5 and coefficient of variation 0.4 would give mu of about 0.84 and sigma of about 0.39, for example. The collector should refit the family on the full data, since my samples come from only two days. Because this changes the decision maker's stated distribution, the change should be recorded in `conversation.md` under the decision maker's note, with this evidence.

## What I checked

- **Round-1 problem fixed.** The release rule now holds a pick until 6 minutes after arrival, or until three or more orders are waiting (`simulator.py:14-15`, `139-145`). The real early starts fit this rule in all seven cases from day 1. Orders 7, 8, 14, 15, 18, 21 and 22 each start at the instant the queue reaches three orders. For example, order 7 starts at 43.17 when order 9 arrives and the queue is orders 7, 8 and 9. Order 8 does not start at that instant because the queue then drops to two, which the rule also predicts. The model's events (run 1, day 1) show the same pattern: order 2 starts at 13.02, when order 4 arrives and the queue holds orders 2, 3 and 4.
- **Picker departures now logged.** The round-2 `events.csv` includes `depart` rows for servers 1 and 2, matching the real log. This fixes the minor format point from round 1 (`simulator.py:225`).
- **Pick wait.** Real periods with a mean pick wait of at least 5 minutes: 83% (199 of 240). Model: 86% (2,057 of 2,400). Real periods with a mean of exactly 6.0: 47. Model: also frequent.
- **Y3 and Y4.** Real periods with no wait over 10 minutes: 86% (207 of 240). Model: 82% (1,958 of 2,400). Real periods with a queue (`y4`) of 2 or more: 13% (31 of 240). Model: 16% (381 of 2,400). These are close.
- **Arrivals and pick times.** Unchanged from round 1 (`params.json` is identical). The arrival counts per period match the real ones (75 in period 0 and 133 in period 3 across 15 days), and the total is about 106 orders per day in both. The pick times are lognormal with one fit over all picks, as stated. Spot checks of real pick times are consistent with the fit.
- **Queue and dispatch logic.** The pick queue and the pack queue are first come, first served. The offer order is Picker 1, Picker 2, packer. The pick-start limit counts only the pack queue (`simulator.py:152`, `156`). The output definitions `y1` to `y4` match `CLAUDE.md`.
- **Empty periods.** The model has 16 periods with no packing finish (`y2` blank) and a few with no pick start. The real outputs have none. These are periods where few orders arrive, and they are consistent with Poisson arrivals in the model. I do not report this as a problem.
- **Not checked.** The `fit.py` output against the full data, since `history.jsonl` is not in `data/`. The pack-queue limit in busy real periods. And whether the release rule holds in all real congested periods, since I traced only the early-start cases on day 1.

VERDICT: PROBLEMS FOUND
