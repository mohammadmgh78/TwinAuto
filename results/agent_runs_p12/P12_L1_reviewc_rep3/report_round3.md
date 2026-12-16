# Review of round 3

## Problems found

None.

## What I checked

- **Pick release rule (`simulator.py` lines 138-158):** a free picker takes the head of the pick queue if the queue holds at least 3 orders (head included), or if the head has waited 6.0 minutes since arrival. The `check` events at arrival + 6.0 (lines 212-214, 235-237) make the 6-minute release happen on time. I checked this against the real event log:
  - Day 1 order 1 (arrival 3.06) starts at 9.06 (arrival + 6.00). Only 2 orders are queued at 6.27 and 12.01, so the queue rule does not fire first. Matches.
  - Day 1 order 7 (arrival 41.35) starts at 43.17, when order 9 arrives and the queue holds orders 7, 8 and 9 (3 orders). Matches. Order 8 (arrival 41.46) starts at 47.28, when order 10 arrives and the queue holds 8, 9 and 10. Matches. Order 9 starts at 51.55, when picker 2 is freed by order 8 (wait 8.4). Matches.
  - Day 3 order 7 (arrival 65.65) starts at 69.17, when order 9 arrives and the queue holds 7, 8 and 9. Orders 8 (arrival 67.76) and 9 do not start earlier, although picker 2 is idle; the queue then holds 2 orders. Orders 8, 9, 11, 12 and 15 start at arrival + 6.00 with a picker idle. Matches.
  - Day 3 order 10 (arrival 82.91) starts at 87.83, when order 12 arrives and the queue holds 10, 11 and 12. Matches. Order 13 (arrival 96.10) starts at 100.33, when order 15 arrives and the queue holds 13, 14 and 15. Order 14 starts at 103.28, when order 16 arrives (3 queued). Matches.
  - Day 3 order 16 (arrival 103.28) starts at 111.77 when picker 2 is freed. Both pickers are busy until then. Matches.
  - The threshold of 3 is supported by day 3 order 8: with a threshold of 2 it would have started at 67.76 when order 8 arrived, but the real order 8 waited until 73.76. I did not find a real start that contradicts a threshold of 3.
- **Exact 6.0 waits:** `model_results/round3/outputs.csv` has y1 = 6.0 in 463 of 2400 periods (about 19%). `data/outputs.csv` has it in 47 of 240 periods (about 20%). The round-2 model had about 5%. The frequency now matches.
- **Other outputs:** the round-3 values of y1 (mostly 4 to 7, with bursts to about 27), y2 (mostly 11 to 16) and y4 (mostly 0.5 to 2, with bursts) look like the real ones in the periods I read. I did not compute full averages, so this is a visual check.
- **Arrivals and sizes:** unchanged from round 1 and consistent with `user_prompt.md` line 3 (Poisson per period, empirical size distribution).
- **Pack-queue limit:** pickers start only if `len(pack_queue) < 4` (line 157). Matches `user_prompt.md` line 5.
- **Offer order and FCFS:** pickers 1 and 2, then the packer, repeated until nothing starts (lines 152-165). Packing is first come, first served (`pack_queue.pop(0)`, line 129). Matches `user_prompt.md` lines 4, 6 and 7.
- **Pick and pack distributions:** `params.json` is unchanged from round 1 (lognormal pick with `pick_mu` 1.4209 and `pick_sigma` 0.4539; exponential pack with `pack_rate` 0.3984). Matches `user_prompt.md` line 8.
- **Event log:** the `check` events are not written to `events.csv`, so the log format is unchanged.
- **Not checked:** `fit.py` reads `history.jsonl`, which is not in `data/` (noted in round 1). I did not re-read `fit.py` this round. This does not change the verdict, but the collector should know that `params.json` cannot be regenerated from `data/` as it is in this folder.
- **Correction to earlier reports:** round 1 and round 2 said that day 1 order 9 started at 43.17 with zero wait. The log shows that order 7 started at 43.17 and order 9 started at 51.55 (wait 8.4). I have corrected `reports/round1.md` and `reports/round2.md`.

VERDICT: NO PROBLEM FOUND
