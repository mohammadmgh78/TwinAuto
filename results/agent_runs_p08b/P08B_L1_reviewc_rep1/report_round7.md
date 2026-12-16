# Review of round 7

## Problems found

### 1. Standard balks in the 300–330 minute window are about 40% too few in the model (`model/sim/simulator.py`, arrivals and balking, lines 189–196)

**What the model does.** Arrivals in each period are Poisson with the period's rate (`params.json` `lambda_P`, `lambda_S`), and a Standard caller balks when 5 or more callers are waiting (`_BALK_THRESHOLD`, line 14). The model's arrivals in this window are right. Calls (arrivals plus balks) in the two 15-minute halves were 211 real and 213.6 model (per 15 days) for 300–315 min, and 215 real and 210.3 model for 315–330 min. The total call stream for this window therefore matches.

**What the real system does.** Of the calls in 300–330 minutes, the real centre balks 49 Standard calls in 15 days (11.5% of about 426 calls). The model balks 294 in 10 runs, which is 29.4 per 15 days (6.9% of about 424 calls). The gap is in the balk probability at a given arrival, not in the number of arrivals.

**Evidence.**
- Real Standard balks at 300–330 min, spread over many days (for example day 4, day 6, day 9, day 14 and day 15 each have 5 or more): 49 in total.
- The same window was 29 in round 3 and 29 in round 7, so the gap has persisted through several rounds.
- The adjacent window (330–360 min) matches: real 52 in 15 days, model 48.4 per 15 days (round 7).
- Poisson check: 49 against 29.4 is very unlikely (p well below 0.01). The real balks cluster in time, so the real count is overdispersed and the Poisson p-value overstates the evidence; but the gap is still about 1.7 times, which is large.

**What the rule should be.** I cannot identify the cause from the code and results. The model's queue at 300–330 min is too short for the real Standard callers to balk as often. Candidate causes: the real queue builds up within period 10 in a way that a constant period rate does not capture (for example through a long service run at the start of the window); the service distribution differs for calls in this window; or the patience rule differs when the queue is long. The collector should compare the real and model queue length (number of Standard callers waiting) at arrivals in this window, and check whether the real service durations in this window are longer than in other windows. The model should then be changed to reproduce both the balk count and the mean waits in this window.

### 2. The fitting script still cannot reproduce the patience bounds or the other inputs (`model/sim/fit.py`, `params.json`)

**What the code does.** `fit.py` now fits the patience bounds `a` and `b` from `history.jsonl` by replaying the queue (lines 23–79), and writes them to `params.json` (`patience_a = 2.0`, `patience_b = 5.0`). The replay reads `history.jsonl`, which is not in `data/`; the data folder has `events.csv` and `outputs.csv` only. So the script cannot be run on the data as given, and the bounds, the arrival rates, `mu`, `sigma` and `n_service` in `params.json` cannot be reproduced from the code.

**What the values show.** The patience bounds are the same as in round 6, where they were hard-coded. Their estimators are plausible: `a` is the smallest wait at which a Standard caller started while a Premium caller waited (a bound from above on `a`), and `b` is the largest wait of a Premium start while a Standard caller waited (a bound from below on `b`). I could not check the replay, because its input file does not exist. The 2.0 and 5.0 values are consistent with the ten real choices in `events.csv` that I listed in round 6.

**What the rule should be.** Make `fit.py` read `data/events.csv` (as in round 4): the arrival times come from the `arrive` rows, the queue and the waits from the `start`, `balk` and `depart` rows, and the service times from `depart − start`. Regenerate `params.json` from that script and record it.

## What I checked

- **Patience carry-over (round 6, problem 1)**: fixed. `simulator.py` line 160 now draws from `[max(w0, pa), pb]`, which is the correct conditional distribution. The round-7 Standard tail moved only slightly, as expected.
- **Totals**: model starts 48,671 over 150 run-days (324.5 per day; real 324.0). Model calls 51,158 (341 per day; real 342.1). Standard balks 2,444 (16.3 per day; real 17.7). Premium balks 26. These are identical to round 6, which is expected: with work-conserving dispatch, the queue length does not depend on which waiting caller is chosen, so changing the patience rule changes the waits but not the counts.
- **Premium tail**: model period rows with `y1` ≥ 3 min: 260 of 2,400 (10.8%); real 32 of 240 (13.3%). Within sampling noise (about 26 expected against 32 observed; p ≈ 0.1).
- **Standard tail**: model `y2` ≥ 3 min: 392 of 2,400 (16.3%); real 43 of 240 (17.9%). Within noise.
- **Premium balks**: 26 model against about 40 expected from the real rate (0.27 per day over 150 run-days). The real rate rests on only 4 real balks in 15 days, so its own uncertainty is wide; I do not count this as a problem.
- **Blank outputs**: 6 period rows with a blank `y1` or `y3`, which are periods with no Premium calls; expected from Poisson with these rates.
- **Not checked**: the period-by-period agreement of `y1`–`y4` for all 2,400 rows; the replay in `fit.py` (its input is absent); and the choice of patience distribution (uniform on [2, 5] is consistent with the real choices I could read, but its shape is not tested).

VERDICT: PROBLEMS FOUND
